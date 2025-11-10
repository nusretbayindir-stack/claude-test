// agents/_example_runner.ts
import llm from "../tools/llm.tool";

const sys = "You are a concise assistant.";
const usr = "Summarize in one sentence: Why PSL is effective for cold outreach?";

const res = await llm.generate({
  system: sys,
  prompt: usr,
  maxTokens: 120,
  temperature: 0.2,
  metadata: { agent: "outreach", city: "Brussels", industry: "syndic" }
});

console.log(res.text);
