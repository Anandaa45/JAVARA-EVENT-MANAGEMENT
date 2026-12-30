
const express = require("express");
const { requireAuth, requireAdmin } = require("./auth");

const router = express.Router();

// ==========================================
// AI SERVICE CONFIGURATION
// ==========================================

function getAiServiceConfig() {
    const apiKey = process.env.AI_SERVICE_API_KEY?.trim();
    const configuredUrl = process.env.AI_SERVICE_URL?.trim();

    const isProduction =
        process.env.NODE_ENV === "production" ||
        Boolean(process.env.VERCEL);

    const baseUrl = configuredUrl || (
        isProduction
            ? ""
            : "http://127.0.0.1:8000"
    );

    if (!apiKey) {
        return {
            error: "AI_SERVICE_API_KEY belum tersedia pada environment backend.",
        };
    }

    if (!/^[\x21-\x7E]+$/.test(apiKey)) {
        return {
            error: "Format AI_SERVICE_API_KEY tidak valid.",
        };
    }

    if (!baseUrl) {
        return {
            error: "AI_SERVICE_URL belum diatur pada environment backend.",
        };
    }

    let parsedUrl;

    try {
        parsedUrl = new URL(baseUrl);
    } catch {
        return {
            error: "AI_SERVICE_URL bukan URL yang valid.",
        };
    }

    if (!["http:", "https:"].includes(parsedUrl.protocol)) {
        return {
            error: "AI_SERVICE_URL harus menggunakan HTTP atau HTTPS.",
        };
    }

    if (
        parsedUrl.username ||
        parsedUrl.password ||
        parsedUrl.search ||
        parsedUrl.hash
    ) {
        return {
            error: "AI_SERVICE_URL tidak boleh mengandung kredensial, query, atau fragment.",
        };
    }

    if (
        isProduction &&
        (
            parsedUrl.protocol !== "https:" ||
            ["localhost", "127.0.0.1", "[::1]"]
                .includes(parsedUrl.hostname)
        )
    ) {
        return {
            error: "AI_SERVICE_URL production harus menggunakan URL HTTPS publik.",
        };
    }

    return {
        apiKey,
        baseUrl: parsedUrl.href.replace(/\/+$/, ""),
        hostname: parsedUrl.hostname,
    };
}

// ==========================================
// SAFE ERROR DIAGNOSTICS
// ==========================================

function safeErrorMessage(message, apiKey) {
    let result = String(message || "");

    if (apiKey) {
        result = result.split(apiKey).join("[REDACTED]");
    }

    // Error header dapat memuat nilai rahasia.
    if (/header|byte.?string|invalid character/i.test(result)) {
        return "Invalid HTTP header or character encoding.";
    }

    return result.slice(0, 500);
}

// ==========================================
// AI GENERATION PROXY
// ==========================================

async function generate(path, req, res) {
    const config = getAiServiceConfig();

    if (config.error) {
        console.error("[AI CONFIG ERROR]", config.error);

        return res.status(503).json({
            status: "error",
            message: config.error,
        });
    }

    const requestUrl = `${config.baseUrl}${path}`;
    const startedAt = Date.now();

    console.log("[AI SERVICE REQUEST]", {
        hostname: config.hostname,
        endpoint: path,
        method: "POST",
        nodeVersion: process.version,
        environment: process.env.NODE_ENV,
        vercel: Boolean(process.env.VERCEL),
        apiKeyConfigured: Boolean(config.apiKey),
        apiKeyLength: config.apiKey.length,
        fetchAvailable: typeof fetch === "function",
    });

    try {
        const response = await fetch(requestUrl, {
            method: "POST",

            headers: {
                "Content-Type": "application/json",
                "Accept": "application/json",
                "X-API-Key": config.apiKey,
            },

            body: JSON.stringify(req.body),

            redirect: "error",

            signal: AbortSignal.timeout(600000),
        });

        console.log("[AI SERVICE RESPONSE]", {
            status: response.status,
            ok: response.ok,
            contentType: response.headers.get("content-type"),
            durationMs: Date.now() - startedAt,
        });

        let payload;

        try {
            payload = await response.json();
        } catch (error) {
            console.error("[AI RESPONSE PARSE ERROR]", {
                name: error.name,
                status: response.status,
            });

            return res.status(502).json({
                status: "error",
                message: "AI Service tidak memberikan respons JSON yang valid.",
            });
        }

        return res.status(response.status).json(payload);

    } catch (error) {
        const timedOut =
            error.name === "TimeoutError" ||
            error.name === "AbortError";

        console.error("[AI SERVICE REQUEST FAILED]", {
            name: error.name,
            message: safeErrorMessage(
                error.message,
                config.apiKey
            ),
            code: error.code || null,

            cause: error.cause
                ? {
                    name: error.cause.name || null,
                    message: safeErrorMessage(
                        error.cause.message,
                        config.apiKey
                    ),
                    code: error.cause.code || null,
                }
                : null,

            hostname: config.hostname,
            endpoint: path,
            nodeVersion: process.version,
            durationMs: Date.now() - startedAt,
        });

        return res.status(timedOut ? 504 : 503).json({
            status: "error",
            message: timedOut
                ? "Pembuatan konten AI melewati batas waktu."
                : "AI Service tidak dapat dihubungi. Periksa Runtime Logs backend.",
        });
    }
}

// ==========================================
// GENERATE CAPTION
// ==========================================

router.post(
    "/generate/caption",
    requireAuth,
    requireAdmin,
    (req, res) => generate("/generate/caption", req, res)
);

// ==========================================
// GENERATE POSTER
// ==========================================

router.post(
    "/generate/poster",
    requireAuth,
    requireAdmin,
    (req, res) => generate("/generate/poster", req, res)
);

// ==========================================
// GET SAVED CONTENT
// ==========================================

router.get("/", async (req, res) => {
    try {
        const result = await req.app.locals.db.query(`
            SELECT
                id,
                event_id,
                content_type,
                title,
                content,
                status,
                created_at,
                updated_at
            FROM ai_contents
            ORDER BY created_at DESC
        `);

        res.json({
            status: "success",
            data: result.rows,
        });

    } catch (error) {
        res.status(500).json({
            status: "error",
            message: "Konten gagal diambil.",
            detail: error.code || error.message,
        });
    }
});

// ==========================================
// CREATE CONTENT
// ==========================================

router.post("/", requireAuth, requireAdmin, async (req, res) => {
    const {
        event_id = null,
        content_type = "social_caption",
        title = null,
        content,
        status = "draft",
    } = req.body;

    if (!content || content.length < 3) {
        return res.status(400).json({
            status: "error",
            message: "Content wajib diisi.",
        });
    }

    try {
        const result = await req.app.locals.db.query(`
            INSERT INTO ai_contents (
                event_id,
                content_type,
                title,
                content,
                status,
                created_by
            )
            VALUES ($1, $2, $3, $4, $5, $6)
            RETURNING
                id,
                event_id,
                content_type,
                title,
                content,
                status,
                created_at
        `, [
            event_id,
            content_type,
            title,
            content,
            status,
            req.user.sub,
        ]);

        res.status(201).json({
            status: "success",
            data: result.rows[0],
        });

    } catch (error) {
        res.status(500).json({
            status: "error",
            message: "Konten gagal dibuat.",
        });
    }
});

// ==========================================
// UPDATE CONTENT
// ==========================================

router.put("/:id", requireAuth, requireAdmin, async (req, res) => {
    const { title, content, status } = req.body;

    const result = await req.app.locals.db.query(`
        UPDATE ai_contents
        SET
            title = COALESCE($1, title),
            content = COALESCE($2, content),
            status = COALESCE($3, status),
            updated_at = NOW()
        WHERE id = $4
        RETURNING
            id,
            title,
            content,
            status,
            updated_at
    `, [
        title,
        content,
        status,
        req.params.id,
    ]);

    if (!result.rows[0]) {
        return res.status(404).json({
            status: "error",
            message: "Konten tidak ditemukan.",
        });
    }

    res.json({
        status: "success",
        data: result.rows[0],
    });
});

// ==========================================
// DELETE CONTENT
// ==========================================

router.delete("/:id", requireAuth, requireAdmin, async (req, res) => {
    const result = await req.app.locals.db.query(`
        DELETE FROM ai_contents
        WHERE id = $1
        RETURNING id
    `, [req.params.id]);

    if (!result.rows[0]) {
        return res.status(404).json({
            status: "error",
            message: "Konten tidak ditemukan.",
        });
    }

    res.json({
        status: "success",
        message: "Konten berhasil dihapus.",
    });
});

module.exports = router;
