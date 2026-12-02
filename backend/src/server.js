
const express = require("express");
const cors = require("cors");
const helmet = require("helmet");

const app = express();
const PORT = 5000;

app.use(helmet());
app.use(cors({
    origin: "http://localhost:5173"
}));
app.use(express.json());

// API pengecekan server
app.get("/api/health", (req, res) => {
    res.json({
        status: "success",
        message: "JAVARA Backend is running!"
    });
});

app.listen(PORT, () => {
    console.log(`Server berjalan di http://localhost:${PORT}`);
});
