# SPDX-License-Identifier: AGPL-3.0-or-later
"""Unit & integration tests for JAKA rebranding and Local Video import/processing."""

import os
import subprocess
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from jaka import app as jaka_app
from jaka import brand_kit, storage_manager, studio_service, vault_service
from jaka.clipper import highlights, subtitles, transcriber


def _create_tiny_mp4(path: str, duration_s: float = 2.0) -> bool:
    """Generate a tiny valid MP4 with test video + audio via ffmpeg."""
    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "lavfi", "-i", f"color=c=0x1e293b:s=320x240:d={duration_s}",
        "-f", "lavfi", "-i", f"sine=frequency=440:duration={duration_s}",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "ultrafast",
        "-c:a", "aac", "-shortest",
        path,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=30, check=False)
    return res.returncode == 0 and os.path.isfile(path) and os.path.getsize(path) > 0


class TestJakaLocalVideo(unittest.TestCase):
    def setUp(self):
        self._tmpdir = tempfile.TemporaryDirectory()
        self.root = self._tmpdir.name
        self.vault_dir = os.path.join(self.root, "vault")
        os.makedirs(self.vault_dir, exist_ok=True)
        self._orig_env = os.environ.get("MEDIA_STORAGE_DIR")
        os.environ["MEDIA_STORAGE_DIR"] = self.vault_dir
        storage_manager.invalidate_storage_root_cache()
        self.client = TestClient(jaka_app.app, base_url="http://localhost:8000")

    def tearDown(self):
        if self._orig_env is None:
            os.environ.pop("MEDIA_STORAGE_DIR", None)
        else:
            os.environ["MEDIA_STORAGE_DIR"] = self._orig_env
        storage_manager.invalidate_storage_root_cache()
        self._tmpdir.cleanup()

    def test_home_page_has_jaka_brand_and_local_video_ui(self):
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        html = res.text
        self.assertIn("<title>JAKA", html)
        self.assertIn("jaka-theme.css", html)
        self.assertIn("jaka-local.js", html)
        self.assertIn("jakaLocalDropzone", html)
        self.assertIn("btnWorkspaceImportLocal", html)
        self.assertIn("btn-vault-plat-local", html)

    def test_storage_category_and_bucket_for_local_video(self):
        self.assertEqual(storage_manager.CATEGORY_MAP["local_video"], "06-Local-Videos")
        self.assertEqual(storage_manager.ACTION_CATEGORY_MAP["type_local_video"], "06-Local-Videos")
        self.assertEqual(storage_manager.ACTION_CATEGORY_MAP["type_local_ai_clip"], "01-AI-Clips")
        self.assertEqual(jaka_app.get_action_workspace_bucket("type_local_video"), "local_video")
        self.assertEqual(jaka_app.get_action_workspace_bucket("type_local_ai_clip"), "ai_clip")
        self.assertEqual(jaka_app.get_action_workspace_bucket("type_local_clip"), "yt_trim")
        self.assertEqual(jaka_app.get_action_workspace_bucket("type_local_mp3"), "audio_mp3")

    def test_probe_rejects_missing_or_unsupported(self):
        r1 = self.client.post("/api/local/probe", json={"file_path": os.path.join(self.root, "nope.mp4")})
        self.assertEqual(r1.status_code, 404)

        txt_file = os.path.join(self.root, "notes.txt")
        Path(txt_file).write_text("hello", encoding="utf-8")
        r2 = self.client.post("/api/local/probe", json={"file_path": txt_file})
        self.assertEqual(r2.status_code, 400)

    def test_import_path_and_studio_mode(self):
        sample = os.path.join(self.root, "downloaded_clip.mp4")
        if not _create_tiny_mp4(sample):
            self.skipTest("ffmpeg unavailable in test environment")

        # Probe works
        probe_res = self.client.post("/api/local/probe", json={"file_path": sample})
        self.assertEqual(probe_res.status_code, 200)
        info = probe_res.json()["info"]
        self.assertEqual(info["filename"], "downloaded_clip.mp4")
        self.assertGreater(info["duration"], 1.0)
        self.assertEqual(info["width"], 320)
        self.assertEqual(info["height"], 240)

        # Import directly into Workspace
        imp_res = self.client.post(
            "/api/local/import-path",
            json={"file_path": sample, "workspace_name": "My Local Clip"},
        )
        self.assertEqual(imp_res.status_code, 200)
        body = imp_res.json()
        self.assertEqual(body["status"], "success")
        proj_id = body["project_id"]
        self.assertTrue(proj_id)

        # Appears in Vault projects and opens as Full Video Studio project
        projects = vault_service.list_vault_projects()
        proj = next((p for p in projects if p.get("project_id") == proj_id), None)
        self.assertIsNotNone(proj)
        self.assertEqual(proj["platform"], "local")
        self.assertEqual(studio_service.get_studio_mode(proj), "full_video")

        # Storage stats classify it under local_video
        stats = vault_service.get_storage_stats()
        local_bucket = next((b for b in stats["breakdown"] if b["key"] == "local_video"), None)
        self.assertIsNotNone(local_bucket)
        self.assertGreaterEqual(local_bucket["files"], 1)

    def test_streaming_upload_staging_and_subtitle(self):
        sample = os.path.join(self.root, "stream_test.mp4")
        if not _create_tiny_mp4(sample):
            self.skipTest("ffmpeg unavailable in test environment")

        raw_bytes = Path(sample).read_bytes()
        # 1) Stage for Home Deck
        up_res = self.client.post(
            "/api/local/upload?filename=stream_test.mp4&import_to_workspace=false",
            content=raw_bytes,
            headers={"Content-Type": "application/octet-stream"},
        )
        self.assertEqual(up_res.status_code, 200)
        staged = up_res.json()
        self.assertEqual(staged["status"], "staged")
        staged_path = staged["file_path"]
        self.assertTrue(os.path.isfile(staged_path))

        # 2) Attach .srt subtitle sidecar
        srt_payload = b"1\n00:00:00,000 --> 00:00:02,000\nHalo dari video lokal JAKA!\n"
        srt_res = self.client.post(
            f"/api/local/upload-subtitle?video_path={staged_path}",
            content=srt_payload,
            headers={"Content-Type": "application/octet-stream"},
        )
        self.assertEqual(srt_res.status_code, 200)
        srt_path = srt_res.json()["subtitle_path"]
        self.assertTrue(os.path.isfile(srt_path))

        # 3) Transcriber picks up adjacent .srt automatically
        tx = transcriber.transcribe_local(staged_path, video_url=staged_path)
        self.assertEqual(tx["provider"], "Local SRT Subtitles")
        self.assertEqual(len(tx["segments"]), 1)
        self.assertIn("JAKA", tx["segments"][0]["text"])

        # Cleanup staged files
        for fp in (staged_path, srt_path):
            if os.path.exists(fp):
                os.remove(fp)

    def test_process_local_video_trim_and_mp3_policy(self):
        sample = os.path.join(self.root, "proc_local.mp4")
        if not _create_tiny_mp4(sample, duration_s=3.0):
            self.skipTest("ffmpeg unavailable in test environment")

        # AI Clipper policy allows local videos (no 400 "YouTube URLs only")
        req = jaka_app.ProcessRequest(
            local_file_path=sample,
            action="type_local_ai_clip",
        )
        jaka_app._enforce_ai_clip_platform_policy(req)

        # Submit a local MP3 extraction job and wait briefly for completion
        res = self.client.post(
            "/api/process",
            json={
                "local_file_path": sample,
                "action": "type_local_mp3",
                "workspace_name": "Local Audio Test",
            },
        )
        self.assertEqual(res.status_code, 200)
        job_id = res.json()["job_id"]
        deadline = time.time() + 20.0
        status = None
        while time.time() < deadline:
            st = self.client.get(f"/api/status/{job_id}").json()
            status = st.get("status")
            if status in ("completed", "failed"):
                break
            time.sleep(0.2)
        self.assertEqual(status, "completed")

    def test_mobile_and_creative_controls_markup(self):
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        html = res.text
        for token in (
            "jakaMobileBottomNav",
            "subtitleStyleMenu",
            "nicheMenu",
            "customNicheInput",
            "hookMenu",
            "customHookTextInput",
        ):
            self.assertIn(token, html)

        css = self.client.get("/assets/ui/jaka-theme.css").text
        self.assertIn(".jaka-mobile-bottom-nav", css)
        self.assertIn(".jaka-studio-mob-tabs", css)

    def test_niche_hook_guidance_and_styled_subtitle_hook_banner(self):
        llm_txt, kw = highlights.build_niche_hook_guidance(
            niche="business",
            hook_style="curiosity",
            hook_text="Jangan skip rahasia omzet ini!",
        )
        self.assertIn("Bisnis & Keuangan", llm_txt)
        self.assertIn("Curiosity", llm_txt)
        self.assertIn("Jangan skip rahasia omzet ini!", llm_txt)
        self.assertIn("omzet", kw.lower())

        custom_llm, custom_kw = highlights.build_niche_hook_guidance(niche="Kuliner Nusantara")
        self.assertIn("Kuliner Nusantara", custom_llm)
        self.assertIn("Kuliner Nusantara", custom_kw)

        # Styled subtitles + Hook Banner PNG generation
        cues = [{"start": 0.5, "end": 2.5, "text": "Halo kreator JAKA"}]
        rendered = subtitles.render_cues(
            cues, 720, 1280, self.root, style="amber_karaoke", hook_text="STOP SCROLLING!"
        )
        self.assertEqual(len(rendered), 2)
        self.assertTrue(os.path.isfile(rendered[0][2]))
        self.assertEqual(rendered[0][3], "H*0.14")
        self.assertTrue(os.path.isfile(rendered[1][2]))
        args = subtitles.overlay_args(rendered, "scale=720:1280")
        fc = args[args.index("-filter_complex") + 1]
        self.assertIn("y=H*0.14", fc)
        self.assertIn("y=H*0.86-h", fc)

    def test_studio_import_srt_and_process_request_fields(self):
        req = jaka_app.ProcessRequest(
            url="https://youtu.be/dQw4w9WgXcQ",
            action="type_yt_ai_clip",
            niche="tech",
            hook_style="bold_claim",
            hook_text="AI ini gantiin cara edit video!",
            subtitle_style="amber_karaoke",
        )
        self.assertEqual(req.niche, "tech")
        self.assertEqual(req.hook_style, "bold_claim")
        self.assertEqual(req.subtitle_style, "amber_karaoke")

        sample = os.path.join(self.root, "studio_srt_test.mp4")
        if not _create_tiny_mp4(sample):
            self.skipTest("ffmpeg unavailable in test environment")

        imp = self.client.post(
            "/api/local/import-path",
            json={"file_path": sample, "workspace_name": "SRT Studio Test"},
        ).json()
        proj_id = imp["project_id"]

        srt_bytes = b"1\n00:00:00,000 --> 00:00:01,500\nBaris pertama subtitle\n\n2\n00:00:01,500 --> 00:00:03,000\nBaris kedua\n"
        srt_res = self.client.post(
            f"/api/studio/{proj_id}/import-srt",
            content=srt_bytes,
            headers={"Content-Type": "application/octet-stream"},
        )
        self.assertEqual(srt_res.status_code, 200)
        data = srt_res.json()
        self.assertEqual(data["count"], 2)
        self.assertEqual(data["cues"][0]["text"], "Baris pertama subtitle")

        # Studio page renders mobile switcher & add cue controls
        st_page = self.client.get(f"/studio/{proj_id}")
        self.assertEqual(st_page.status_code, 200)
        self.assertIn("jakaStudioMobileTabs", st_page.text)
        self.assertIn("btnAddSubtitleCue", st_page.text)
        self.assertIn("btnImportStudioSrt", st_page.text)
        self.assertIn("btnAutoTranscribeStudio", st_page.text)
        self.assertIn("safeZoneOverlay", st_page.text)
        self.assertIn("brandWatermarkOverlay", st_page.text)
        self.assertIn('data-fv-tab="subtitle"', st_page.text)

    def test_brand_kit_api_logo_watermark_and_full_video_subtitle_export(self):
        bk_file = os.path.join(self.root, "brand_kit.json")
        bk_assets = os.path.join(self.root, "brand_assets")
        with patch.dict(os.environ, {"JAKA_BRAND_KIT_FILE": bk_file, "JAKA_BRAND_ASSETS_DIR": bk_assets}):
            # 1) Default Brand Kit
            g1 = self.client.get("/api/brand-kit")
            self.assertEqual(g1.status_code, 200)
            self.assertFalse(g1.json()["brand_kit"]["enabled"])

            # 2) Save Brand Kit settings
            s1 = self.client.post("/api/brand-kit", json={
                "enabled": True,
                "handle_text": "@jakastudio",
                "position": "bottom_left",
                "opacity": 78,
                "scale": 105,
                "accent_color": "#14b8a6",
                "default_subtitle_style": "amber_karaoke",
            })
            self.assertEqual(s1.status_code, 200)
            bk = s1.json()["brand_kit"]
            self.assertTrue(bk["enabled"])
            self.assertEqual(bk["handle_text"], "@jakastudio")
            self.assertEqual(bk["position"], "bottom_left")
            self.assertEqual(bk["default_subtitle_style"], "amber_karaoke")

            # 3) Upload & serve Brand Kit PNG logo
            import io
            from PIL import Image
            buf = io.BytesIO()
            Image.new("RGBA", (64, 64), (245, 158, 11, 255)).save(buf, format="PNG")
            up = self.client.post(
                "/api/brand-kit/logo?filename=channel.png",
                content=buf.getvalue(),
                headers={"Content-Type": "application/octet-stream"},
            )
            self.assertEqual(up.status_code, 200)
            logo_url = up.json()["brand_kit"]["logo_url"]
            self.assertTrue(logo_url.startswith("/brand-assets/"))
            logo_get = self.client.get(logo_url)
            self.assertEqual(logo_get.status_code, 200)

            # 4) Render watermark PNG directly
            wm_out = os.path.join(self.root, "wm_test.png")
            wm = brand_kit.render_brand_watermark_png(up.json()["brand_kit"], 720, 1280, wm_out)
            self.assertIsNotNone(wm)
            self.assertTrue(os.path.isfile(wm_out))
            self.assertIn("H-h-", wm[2])

            # 5) Settings Brand Kit markup present on Home
            home = self.client.get("/").text
            self.assertIn('data-settings-nav="brandkit"', home)
            self.assertIn("settingsBrandKitSection", home)
            self.assertIn("bkPreviewCanvas", home)

            # 6) Full Video Studio Auto-Transcribe + Subtitle & Brand Kit Export E2E
            sample = os.path.join(self.root, "fv_sub_brand.mp4")
            if not _create_tiny_mp4(sample, duration_s=2.5):
                self.skipTest("ffmpeg unavailable in test environment")

            # Add adjacent .srt so auto-transcribe runs deterministically offline
            Path(os.path.join(self.root, "fv_sub_brand.srt")).write_text(
                "1\n00:00:00,200 --> 00:00:02,000\nSubtitle otomatis Full Video Studio!\n",
                encoding="utf-8",
            )
            imp = self.client.post(
                "/api/local/import-path",
                json={"file_path": sample, "workspace_name": "FV Sub Brand Test"},
            ).json()
            proj_id = imp["project_id"]
            clip_id = imp["item"]["id"]

            tx_res = self.client.post(f"/api/studio/{proj_id}/auto-transcribe/{clip_id}", json={})
            self.assertEqual(tx_res.status_code, 200)
            tx_data = tx_res.json()
            self.assertEqual(tx_data["count"], 1)
            self.assertIn("Full Video Studio", tx_data["cues"][0]["text"])

            # Export Full Video Studio clip with subtitles + Brand Kit watermark burned in
            out_path, dl_name, err = studio_service.export_studio_clip(
                proj_id,
                clip_id,
                {
                    "start": 0.0,
                    "end": 2.5,
                    "subStyle": "amber_karaoke",
                    "cues": tx_data["cues"],
                    "brandKitEnabled": True,
                },
            )
            self.assertIsNone(err)
            self.assertTrue(out_path and os.path.isfile(out_path))
            self.assertGreater(os.path.getsize(out_path), 1000)

            # Delete logo cleanly
            del_res = self.client.delete("/api/brand-kit/logo")
            self.assertEqual(del_res.status_code, 200)
            self.assertEqual(del_res.json()["brand_kit"]["logo_url"], "")

    def test_social_pack_mobile_qr_and_batch_queue_e2e(self):
        # 1) Social Caption Pack API (ID & EN)
        sp_res = self.client.post("/api/social-pack/generate", json={
            "title": "Cara Bangun Bisnis Dari Nol",
            "transcript": "Rahasia omzet naik cepat adalah fokus pada retensi pelanggan.",
            "niche": "business",
            "hook_style": "curiosity",
            "language": "id",
            "use_ai": False,
        })
        self.assertEqual(sp_res.status_code, 200)
        pack = sp_res.json()["pack"]
        for plat in ("tiktok", "reels", "shorts"):
            self.assertIn(plat, pack["platforms"])
            p_obj = pack["platforms"][plat]
            self.assertTrue(p_obj["title"])
            self.assertTrue(p_obj["caption"])
            self.assertTrue(p_obj["hashtags"])
            self.assertIn("#bisnis", [t.lower() for t in p_obj["hashtags"]])

        # 2) Mobile Companion & Scannable QR Code SVG
        qr_res = self.client.get("/api/system/mobile-access")
        self.assertEqual(qr_res.status_code, 200)
        qr_data = qr_res.json()
        self.assertIn("<svg", qr_data["qr_svg"])
        self.assertIn(":8000", qr_data["lan_url"])

        # Verify Home markup contains Batch Queue, Social Pack modal, and Mobile QR pane
        home_html = self.client.get("/").text
        for token in (
            "heroModeTabBatch",
            "jakaBatchPanel",
            "socialPackModal",
            "settingsMobileQrSection",
            "jakaMobileQrBox",
        ):
            self.assertIn(token, home_html)

        # 3) Batch Queue E2E with 2 local videos (sequential import)
        v1 = os.path.join(self.root, "batch_clip_one.mp4")
        v2 = os.path.join(self.root, "batch_clip_two.mp4")
        if not (_create_tiny_mp4(v1, duration_s=1.5) and _create_tiny_mp4(v2, duration_s=1.5)):
            self.skipTest("ffmpeg unavailable in test environment")

        b_start = self.client.post("/api/batch/start", json={
            "mode": "download",
            "items": [
                {"local_file_path": v1, "title": "batch_clip_one.mp4"},
                {"local_file_path": v2, "title": "batch_clip_two.mp4"},
            ],
        })
        self.assertEqual(b_start.status_code, 200)
        batch_id = b_start.json()["batch_id"]

        deadline = time.time() + 25.0
        snap = None
        while time.time() < deadline:
            snap = self.client.get(f"/api/batch/status/{batch_id}").json()
            if snap["status"] in ("completed", "partial", "failed", "cancelled"):
                break
            time.sleep(0.25)

        self.assertIsNotNone(snap)
        self.assertEqual(snap["status"], "completed")
        self.assertEqual(snap["completed_count"], 2)
        self.assertTrue(all(it.get("project_id") for it in snap["items"]))

    def test_pwa_routes_desktop_launcher_and_terminal_cli(self):
        # 1) PWA manifest, Service Worker & Favicon
        m_res = self.client.get("/manifest.webmanifest")
        self.assertEqual(m_res.status_code, 200)
        manifest = m_res.json()
        self.assertEqual(manifest["short_name"], "JAKA")
        self.assertEqual(manifest["display"], "standalone")
        self.assertEqual(len(manifest["icons"]), 2)

        sw_res = self.client.get("/sw.js")
        self.assertEqual(sw_res.status_code, 200)
        self.assertIn("jaka-shell", sw_res.text)
        self.assertEqual(sw_res.headers.get("service-worker-allowed"), "/")

        ico_res = self.client.get("/favicon.ico")
        self.assertEqual(ico_res.status_code, 200)
        self.assertGreater(len(ico_res.content), 100)

        # 2) Home includes PWA manifest link & Install button
        home = self.client.get("/").text
        self.assertIn('rel="manifest" href="/manifest.webmanifest"', home)
        self.assertIn("btnInstallJakaPwa", home)

        # 3) Terminal CLI parser & ASCII QR helper
        from jaka import cli as jaka_cli
        parser = jaka_cli.build_parser()
        parsed = parser.parse_args(["download", "https://youtu.be/abc", "--clip", "--niche", "tech", "--sub", "amber_karaoke"])
        self.assertEqual(parsed.command, "download")
        self.assertTrue(parsed.clip)
        self.assertEqual(parsed.niche, "tech")
        self.assertEqual(parsed.sub, "amber_karaoke")
        ascii_qr = jaka_cli._render_ascii_qr("http://192.168.1.10:8000")
        self.assertGreater(len(ascii_qr.splitlines()), 10)


if __name__ == "__main__":
    unittest.main()
