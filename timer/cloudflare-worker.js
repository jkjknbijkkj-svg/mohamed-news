// An outside timer for the post workflow.
//
// GitHub starts scheduled runs late or not at all under load: on 2026-12-13 no
// scheduled run started between 08:06 and 22:09 UTC, so the 12:30 and 18:00
// posts never went out. Cloudflare's cron triggers fire on time, so this worker
// asks GitHub to start the post workflow every 30 minutes. A run with nothing
// due ends at once ("No slot is due right now"), and a slot already posted is
// never posted twice, so extra starts are harmless. The GitHub schedule in
// .github/workflows/post.yml stays as a backup.
//
// Setup (Cloudflare dashboard, see timer/README_AR.md):
//   secret  GH_TOKEN  a fine-grained GitHub token for this repository only,
//                     with "Actions: Read and write"
//   cron    */30 6-21 * * *   (UTC; covers 07:00 to 22:30 Algiers)

const REPO = "jkjknbijkkj-svg/mohamed-news";
const WORKFLOW = "post.yml";

async function startPostRun(env) {
  const response = await fetch(
    `https://api.github.com/repos/${REPO}/actions/workflows/${WORKFLOW}/dispatches`,
    {
      method: "POST",
      headers: {
        Authorization: `Bearer ${env.GH_TOKEN}`,
        Accept: "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "mohamed-news-timer",
      },
      body: JSON.stringify({ ref: "main", inputs: { slot: "auto", dry_run: "false" } }),
    },
  );
  if (response.status !== 204) {
    throw new Error(`GitHub answered ${response.status}: ${await response.text()}`);
  }
}

export default {
  async scheduled(event, env, ctx) {
    ctx.waitUntil(startPostRun(env));
  },
  // Opening the worker's address shows whether the token is set, nothing more.
  async fetch(request, env) {
    return new Response(env.GH_TOKEN ? "timer ready" : "GH_TOKEN is missing", {
      headers: { "content-type": "text/plain; charset=utf-8" },
    });
  },
};
