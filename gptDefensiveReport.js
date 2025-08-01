require('dotenv').config();
const { OpenAI } = require('openai');

const openai = new OpenAI({
  apiKey: process.env.OPENAI_API_KEY,
});

async function generateDefensiveScoutingReport() {
  const response = await openai.chat.completions.create({
    model: "gpt-4-turbo",
    messages: [
      {
        role: "system",
        content: "You are a veteran defensive football coach creating scouting reports.",
      },
      {
        role: "user",
        content: `
You’ve received structured data from multiple opponent games.

Fronts: 4-2-5 base, occasional 3-3-5 on 3rd downs  
Coverages: Mostly Cover 4 and Cover 3, occasional Tampa 2  
Blitz Tendencies: Overload blitzes vs motion, delayed LB blitzes vs 3x1  
Motion Response: Safeties rotate down pre-snap when motion goes to trips  
3rd Down Behavior: Shift to 3-3-5, blitz from boundary  
Red Zone: More zone coverage (Cover 2), rarely blitz  
Stunts: DL twist inside vs empty sets

Generate a coaching-level defensive scouting report from this data.
Include tendencies, coaching cues, and potential attack ideas.
        `,
      },
    ],
    temperature: 0.3,
    max_tokens: 800,
  });

  console.log("\n===== DEFENSIVE SCOUTING REPORT =====\n");
  console.log(response.choices[0].message.content);
}

generateDefensiveScoutingReport();
