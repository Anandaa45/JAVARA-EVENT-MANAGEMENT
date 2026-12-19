const express = require("express");
const router = express.Router();

router.get("/dashboard", async (req, res) => {
    try {
        const db = req.app.locals.db;
        const [events, participants, upcoming, attendance] = await Promise.all([
            db.query("SELECT COUNT(*)::int AS total FROM events"),
            db.query("SELECT COUNT(*)::int AS total FROM participants"),
            db.query("SELECT COUNT(*)::int AS total FROM events WHERE event_date >= NOW() AND status <> 'completed'"),
            db.query("SELECT COALESCE(ROUND(100.0 * COUNT(*) FILTER (WHERE attendance_status = 'attended') / NULLIF(COUNT(*), 0), 1), 0)::float AS rate FROM participants"),
        ]);
        res.json({ status: "success", data: { total_events: events.rows[0].total, total_participants: participants.rows[0].total, upcoming_events: upcoming.rows[0].total, attendance_rate: attendance.rows[0].rate } });
    } catch (error) {
        console.error(`GET /api/stats/dashboard failed: ${error.code || error.message}`);
        res.status(500).json({ status: "error", message: "Statistik dashboard gagal diambil.", detail: error.code || error.message });
    }
});

router.get("/charts", async (req, res) => {
    const months = Math.min(Math.max(Number.parseInt(req.query.months, 10) || 6, 1), 24);
    try {
        const db = req.app.locals.db;
        const [history, comparison] = await Promise.all([
            db.query(`
                WITH month_series AS (
                    SELECT generate_series(
                        DATE_TRUNC('month', NOW()) - (($1::int - 1) * INTERVAL '1 month'),
                        DATE_TRUNC('month', NOW()),
                        INTERVAL '1 month'
                    ) AS month
                ), participant_months AS (
                    SELECT DATE_TRUNC('month', registered_at) AS month,
                           COUNT(*)::int AS registered
                    FROM participants
                    WHERE registered_at >= DATE_TRUNC('month', NOW()) - (($1::int - 1) * INTERVAL '1 month')
                      AND registered_at < DATE_TRUNC('month', NOW()) + INTERVAL '1 month'
                    GROUP BY DATE_TRUNC('month', registered_at)
                ), attendance_months AS (
                    SELECT DATE_TRUNC('month', e.event_date) AS month,
                           COUNT(*) FILTER (WHERE p.attendance_status = 'attended')::int AS attended
                    FROM events e
                    JOIN participants p ON p.event_id = e.id
                    WHERE e.event_date >= DATE_TRUNC('month', NOW()) - (($1::int - 1) * INTERVAL '1 month')
                      AND e.event_date < DATE_TRUNC('month', NOW()) + INTERVAL '1 month'
                    GROUP BY DATE_TRUNC('month', e.event_date)
                ), event_months AS (
                    SELECT DATE_TRUNC('month', event_date) AS month,
                           SUM(capacity)::int AS target
                    FROM events
                    WHERE event_date >= DATE_TRUNC('month', NOW()) - (($1::int - 1) * INTERVAL '1 month')
                      AND event_date < DATE_TRUNC('month', NOW()) + INTERVAL '1 month'
                    GROUP BY DATE_TRUNC('month', event_date)
                )
                SELECT TO_CHAR(month_series.month, 'YYYY-MM-DD') AS month_start,
                       COALESCE(event_months.target, 0)::int AS target,
                       COALESCE(participant_months.registered, 0)::int AS registered,
                       COALESCE(attendance_months.attended, 0)::int AS attendance
                FROM month_series
                LEFT JOIN participant_months USING (month)
                LEFT JOIN attendance_months USING (month)
                LEFT JOIN event_months USING (month)
                ORDER BY month_series.month
            `, [months]),
            db.query(`
                SELECT
                    COUNT(*) FILTER (
                        WHERE registered_at >= DATE_TRUNC('month', NOW()) - (($1::int - 1) * INTERVAL '1 month')
                          AND registered_at < DATE_TRUNC('month', NOW()) + INTERVAL '1 month'
                    )::int AS total,
                    COUNT(*) FILTER (
                        WHERE registered_at >= DATE_TRUNC('month', NOW()) - ($1::int * INTERVAL '1 month')
                          AND registered_at < DATE_TRUNC('month', NOW()) - (($1::int - 1) * INTERVAL '1 month')
                    )::int AS previous_total
                FROM participants
            `, [months]),
        ]);
        const total = comparison.rows[0].total;
        const previousTotal = comparison.rows[0].previous_total;
        const growth = previousTotal === 0 ? null : Number((((total - previousTotal) / previousTotal) * 100).toFixed(1));
        res.json({ status: "success", data: { months, history: history.rows, total, growth } });
    } catch (error) {
        console.error(`GET /api/stats/charts failed: ${error.code || error.message}`);
        res.status(500).json({ status: "error", message: "Grafik dashboard gagal diambil.", detail: error.code || error.message });
    }
});

router.get("/history", async (req, res) => {
    try {
        const result = await req.app.locals.db.query(`
            SELECT TO_CHAR(months.month, 'Mon') AS month,
                   COUNT(DISTINCT e.id)::int AS events,
                   COUNT(p.id)::int AS participants
            FROM generate_series(DATE_TRUNC('month', NOW()) - INTERVAL '5 months', DATE_TRUNC('month', NOW()), INTERVAL '1 month') months(month)
            LEFT JOIN events e ON DATE_TRUNC('month', e.created_at) = months.month
            LEFT JOIN participants p ON p.event_id = e.id
            GROUP BY months.month ORDER BY months.month
        `);
        res.json({ status: "success", data: result.rows });
    } catch (error) { res.status(500).json({ status: "error", message: "Riwayat statistik gagal diambil.", detail: error.code || error.message }); }
});

module.exports = router;
