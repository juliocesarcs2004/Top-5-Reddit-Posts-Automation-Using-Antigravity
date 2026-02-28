# Fetch Top Reddit Posts

**Goal**: Fetch the 100 most recent posts related to specific topics ("n8n", "flow", "automation", "bot", "automação") from Reddit, and then extract the 5 posts with the highest engagement (upvotes and comments) from the past week.

**Inputs**:
- Subreddits/terms to search: `r/n8n`, `r/flow`, and search terms `automation`, `bot`, `automação`.
- Timeframe: Past week (7 days).

**Outputs**:
- A JSON/CSV file saved in `.tmp/` containing the top 5 most engaged posts for the given query.
- The standard output should print the extracted posts.

**Tools/Scripts to use**:
- `execution/fetch_reddit_top_posts.py`

**Edge Cases**:
- Reddit API limits: Usually, simple `.json` appending to Reddit URIs works. However, Reddit might block excessive requests (429 Too Many Requests). We should use a custom `User-Agent`.
- No posts found: The script should handle gracefully and return an empty list.
- If the script fails due to rate limits or API changes, self-annealing should happen (update User-Agent or instruct the user to create Reddit API credentials if needed).
