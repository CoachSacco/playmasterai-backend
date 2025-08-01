// server.js

import express from "express";
import cors from "cors";
import dotenv from "dotenv";
import OpenAI from "openai";

dotenv.config();

const app = express();
app.use(cors());
app.use(express.json());

const openai = new OpenAI({
  apiKey: process.env.OPENAI_API_KEY,
});

app.post("/api/insight", async (req, res) => {
  const { frame_number, formation, coverage, blitz, notes } = req.body;

  if (!frame_number) {
    return res.status(400).json({ error: "`frame_number` is required" });
  }

  try {
    const prompt = `
You are a football analyst. Provide a 2-3 sentence coaching insight for frame ${frame_number}.
Formation: ${formation || "Unknown"}
Coverage: ${coverage || "Unknown"}
Blitz: ${blitz ? "Yes" : "No"}
Notes: ${notes || "None"}

Give a useful and specific observation that helps a coach understand the defensive behavior.
`;

    const completion = await openai.chat.completions.create({
      model: "gpt-4o", // You can also use "gpt-4-turbo" or "gpt-3.5-turbo"
      messages: [
        { role: "system", content: "You are a concise but insightful football strategy assistant." },
        { role: "user", content: prompt },
      ],
    });

    const summary = completion.choices[0].message.content.trim();
    res.status(200).json({ summary });
  } catch (err) {
    console.error("OpenAI API error:", err);
    res.status(500).json({ error: "OpenAI request failed" });
  }
});

const PORT = process.env.PORT || 5000;
app.listen(PORT, () => {
  console.log(`✅ Backend server running at http://localhost:${PORT}`);
});
