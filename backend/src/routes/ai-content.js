const express = require("express");
const { requireAuth, requireAdmin } = require("./auth");
const router = express.Router();

function getAiServiceConfig() {
    const apiKey = process.env.AI_SERVICE_API_KEY?.trim();
    const configuredUrl = process.env.AI_SERVICE_URL?.trim();
    const baseUrl = configuredUrl || (
        process.env.NODE_ENV === "production"
            ? ""
            : "http://127.0.0.1:8000"
    );

    if (!apiKey) {
        return {
            error: "AI_SERVICE_API_KEY belum tersedia pada environment backend. Atur variable ini di deployment backend lalu deploy ulang.",
        };
    }

    if (!baseUrl) {
        return {
            error: "AI_SERVICE_URL belum diatur pada environment backend. Isi dengan URL publik AI Service.",
        };
    }

    let parsedUrl;
    try {
        parsedUrl = new URL(baseUrl);
    } catch {
        return { error: "AI_SERVICE_URL harus berupa URL HTTP atau HTTPS yang valid." };
    }

    if (!["http:", "https:"].includes(parsedUrl.protocol)) {
        return { error: "AI_SERVICE_URL harus menggunakan HTTP atau HTTPS." };
    }

    return {
        apiKey,
        baseUrl: baseUrl.replace(/\/$/, ""),
    };
}

async function generate(path, req, res) {
    const config = getAiServiceConfig();
    if (config.error) {
        return res.status(503).json({ status: "error", message: config.error });
    }

    try {
        const response = await fetch(`${config.baseUrl}${path}`, {
            method: "POST",
            headers: { "Content-Type": "application/json", "X-API-Key": config.apiKey },
            body: JSON.stringify(req.body),
            signal: AbortSignal.timeout(600000),
        });
        const payload = await response.json().catch(() => ({}));
        return res.status(response.status).json(payload);
    } catch (error) {
        const timedOut = error.name === "TimeoutError";
        console.error("[AI SERVICE REQUEST FAILED]", {
            name: error.name,
            code: error.cause?.code || null,
        });
        return res.status(timedOut ? 504 : 503).json({
            status: "error",
            message: timedOut
                ? "Pembuatan konten AI melewati batas waktu."
                : "AI Service tidak dapat dihubungi. Periksa AI_SERVICE_URL dan status deployment AI Service.",
        });
    }
}

router.post("/generate/caption", requireAuth, requireAdmin, (req, res) => generate("/generate/caption", req, res));
router.post("/generate/poster", requireAuth, requireAdmin, (req, res) => generate("/generate/poster", req, res));

router.get("/", async (req, res) => { try { const result = await req.app.locals.db.query("SELECT id, event_id, content_type, title, content, status, created_at, updated_at FROM ai_contents ORDER BY created_at DESC"); res.json({ status: "success", data: result.rows }); } catch (error) { res.status(500).json({ status: "error", message: "Konten gagal diambil.", detail: error.code || error.message }); } });
router.post("/", requireAuth, requireAdmin, async (req, res) => { const { event_id = null, content_type = "social_caption", title = null, content, status = "draft" } = req.body; if (!content || content.length < 3) return res.status(400).json({ status: "error", message: "Content wajib diisi." }); try { const result = await req.app.locals.db.query("INSERT INTO ai_contents (event_id, content_type, title, content, status, created_by) VALUES ($1,$2,$3,$4,$5,$6) RETURNING id, event_id, content_type, title, content, status, created_at", [event_id, content_type, title, content, status, req.user.sub]); res.status(201).json({ status: "success", data: result.rows[0] }); } catch (error) { res.status(500).json({ status: "error", message: "Konten gagal dibuat." }); } });
router.put("/:id", requireAuth, requireAdmin, async (req, res) => { const { title, content, status } = req.body; const result = await req.app.locals.db.query("UPDATE ai_contents SET title=COALESCE($1,title), content=COALESCE($2,content), status=COALESCE($3,status), updated_at=NOW() WHERE id=$4 RETURNING id, title, content, status, updated_at", [title, content, status, req.params.id]); if (!result.rows[0]) return res.status(404).json({ status: "error", message: "Konten tidak ditemukan." }); res.json({ status: "success", data: result.rows[0] }); });
router.delete("/:id", requireAuth, requireAdmin, async (req, res) => { const result = await req.app.locals.db.query("DELETE FROM ai_contents WHERE id=$1 RETURNING id", [req.params.id]); if (!result.rows[0]) return res.status(404).json({ status: "error", message: "Konten tidak ditemukan." }); res.json({ status: "success", message: "Konten berhasil dihapus." }); });
module.exports = router;
