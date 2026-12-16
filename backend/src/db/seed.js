const { Pool } = require("pg");
const crypto = require("crypto");
require("dotenv").config({ override: true });

const pool = new Pool({ host: process.env.DB_HOST || "localhost", port: Number(process.env.DB_PORT) || 5432, user: process.env.DB_USER || "postgres", password: process.env.DB_PASSWORD || undefined, database: process.env.DB_NAME || "javara_db" });
const hashPassword = (password, salt = crypto.randomBytes(16).toString("hex")) => `${salt}:${crypto.scryptSync(password, salt, 64).toString("hex")}`;

async function seed() {
    const db = await pool.connect();
    try {
        await db.query("BEGIN");
        await db.query(
            `INSERT INTO users (full_name, email, password_hash, role)
             VALUES ($1, $2, $3, $4)
             ON CONFLICT (email) DO NOTHING`,
            ["JAVARA Admin", "admin@gmail.com", hashPassword("12345678"), "admin"]
        );
        const events = [
            ["Javara Cooking Class", "Workshop kuliner Indonesia", "2026-12-20T10:00:00+07:00", "Jakarta", 100, "published"],
            ["Farm to Table Experience", "Pengalaman bahan lokal", "2026-12-25T13:30:00+07:00", "Bandung", 150, "published"],
            ["Indonesian Food Festival", "Festival pangan nusantara", "2026-12-30T09:00:00+07:00", "Yogyakarta", 300, "planning"],
        ];
        for (const event of events) {
            await db.query("INSERT INTO events (name, description, event_date, location, capacity, status) SELECT $1::varchar,$2::text,$3::timestamptz,$4::varchar,$5::integer,$6::varchar WHERE NOT EXISTS (SELECT 1 FROM events WHERE name = $1::varchar)", event);
        }
        const rows = await db.query("SELECT id, name FROM events ORDER BY id");
        for (const [index, event] of rows.rows.entries()) {
            const people = [["Ayu Lestari", `ayu${index + 1}@example.test`], ["Bima Pratama", `bima${index + 1}@example.test`]];
            for (const person of people) await db.query("INSERT INTO participants (event_id, full_name, email, attendance_status) VALUES ($1::bigint,$2::varchar,$3::varchar,$4::varchar) ON CONFLICT (event_id, email) DO NOTHING", [event.id, person[0], person[1], index === 0 ? "attended" : "registered"]);
        }
        await db.query("COMMIT");
        console.log("Data simulasi event dan peserta berhasil diisi.");
        console.log("Admin demo: admin@gmail.com / 12345678");
    } catch (error) { await db.query("ROLLBACK"); throw error; } finally { db.release(); await pool.end(); }
}

seed().catch((error) => { console.error(`Seed gagal: ${error.code || error.message}`); process.exitCode = 1; });
