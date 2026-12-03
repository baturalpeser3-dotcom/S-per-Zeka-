import express from "express";
import { GoogleGenAI } from "@google/genai";
import path from "path";

const app = express();

app.use(express.json());

app.get("/", (req, res) => {
  res.sendFile(path.join(process.cwd(), "index.html"));
});

app.post("/api/chat", async (req, res) => {
  try {
    const apiKey = process.env.GEMINI_API_KEY;

    if (!apiKey) {
      return res.status(500).json({
        error: "API anahtarı sunucuda ayarlanmamış."
      });
    }

    const message = req.body.message;

    if (typeof message !== "string" || !message.trim()) {
      return res.status(400).json({
        error: "Lütfen bir mesaj yaz."
      });
    }

    const ai = new GoogleGenAI({ apiKey });

    const response = await ai.models.generateContent({
      model: "gemini-3.5-flash-lite",
      contents: message
    });

    res.json({
      reply: response.text || "Yanıt oluşturulamadı."
    });

  } catch (error) {
    console.error("Süper Zeka hatası:", error);

    res.status(500).json({
      error: "Şu anda cevap oluşturulamıyor. Lütfen tekrar dene."
    });
  }
});

const PORT = process.env.PORT || 3000;

app.listen(PORT, () => {
  console.log(`SÜPER ZEKA hazır: ${PORT}`);
});
