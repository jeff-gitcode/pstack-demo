/** Promptfoo local provider for pstack plan review; Ollama loopback only. */
export default class PstackPlanReviewProvider {
  id() {
    return 'pstack-ollama-plan-review';
  }

  async callApi(prompt) {
    const baseUrl = (process.env.PSTACK_OLLAMA_URL ?? 'http://127.0.0.1:11434').replace(/\/$/, '');
    const model = process.env.PSTACK_LIVE_MODEL ?? 'qwen2.5:7b';
    try {
      const response = await fetch(`${baseUrl}/api/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          model,
          prompt,
          stream: false,
          format: 'json',
          options: { temperature: 0, seed: 42, num_predict: 320 },
        }),
      });
      if (!response.ok) throw new Error(`Ollama HTTP ${response.status}`);
      const payload = await response.json();
      if (typeof payload.response !== 'string' || !payload.response.trim()) {
        throw new Error('Ollama returned an empty response');
      }
      return {
        output: payload.response,
        tokenUsage: { total: Number(payload.eval_count ?? 0), completion: Number(payload.eval_count ?? 0) },
      };
    } catch (error) {
      return { output: '', error: error.message };
    }
  }
}
