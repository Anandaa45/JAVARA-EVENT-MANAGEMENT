const express = require("express");
const router = express.Router();

router.get("/", async (req, res) => {
    try {
        const result = await req.app.locals.db.query(
            `SELECT 'participant' AS type, p.full_name AS title, e.name AS subtitle, p.registered_at AS created_at
             FROM participants p JOIN events e ON e.id = p.event_id
             UNION ALL
             SELECT 'event' AS type, e.name AS title, e.status AS subtitle, e.created_at
             FROM events e ORDER BY created_at DESC LIMIT 10`
        );
        res.json({ status: "success", data: result.rows });
    } catch (error) {
        res.status(500).json({ status: "error", message: "Aktivitas gagal diambil.", detail: error.code || error.message });
    }
});

module.exports = router;
