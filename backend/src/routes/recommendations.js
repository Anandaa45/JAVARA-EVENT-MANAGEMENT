const express = require("express");
const { requireAuth } = require("./auth");

const router = express.Router();
const serviceUrl = (process.env.AI_SERVICE_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

router.post("/products", requireAuth, async (req, res) => {
    const { name, description = "", event_id = null } = req.body;
    if (typeof name !== "string" || !name.trim() || (description && typeof description !== "string")) {
        return res.status(400).json({ status: "error", message: "Nama event wajib diisi dan deskripsi harus berupa teks." });
    }
    const apiKey = process.env.AI_SERVICE_API_KEY?.trim();
    if (!apiKey) return res.status(503).json({ status: "error", message: "Rekomendasi produk belum dikonfigurasi." });

    try {
        const response = await fetch(`${serviceUrl}/api/v1/recommendations/products`, {
            method: "POST",
            headers: { "Content-Type": "application/json", "X-API-Key": apiKey },
            body: JSON.stringify({ name: name.trim(), description, event_id }),
            signal: AbortSignal.timeout(30000),
        });
        const payload = await response.json().catch(() => ({}));
        return res.status(response.status).json(payload);
    } catch {
        return res.status(503).json({ status: "error", message: "Layanan rekomendasi produk belum dapat dihubungi." });
    }
});

module.exports = router;
