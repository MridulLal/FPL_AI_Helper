Data sources used by the sample Data Collection Agent

This file documents suggested sources for the FPL_AI_Helper project and
how each helps the prediction agents (Team Selection, Transfer, Chip,
etc.). Use these sources as primary or auxiliary inputs depending on
available access and licensing.

1. Official Fantasy Premier League (FPL) API
   - Endpoints: /api/bootstrap-static/, /api/fixtures/, /api/element-summary/{player_id}/, etc.
   - Why: Primary structured source for players, teams, fixtures, prices, and recent form.
   - Helps: Baseline features (player minutes, total points, position, team, next fixtures).

2. FBref (or StatsBomb / Opta via licensing)
   - Data: xG, shot maps, expected assists (xA), progressive carries, defensive actions.
   - Why: Advanced per-90 metrics give stronger signals than raw goals/assists.
   - Helps: Predicting underlying attacking/defensive threat and sustainability of form.

3. Understat
   - Data: xG/xA at match and player level, shot quality.
   - Why: Public source of xG metrics for expected performance.
   - Helps: Adjust predictions for players over- or under-performing their xG.

4. Transfermarkt / Player Market Data
   - Data: Transfer rumors, market value, historical transfers, injury histories.
   - Why: Useful for long-term transfer decisions and price-change likelihood.
   - Helps: Transfer Recommendation Agent (security of tenure, price growth potential).

5. Club medical/official injury pages, press reports, Twitter feeds (trusted reporters)
   - Data: Injury status, expected return dates, rest/rotation hints.
   - Why: Injuries and rotation have large short-term effects on minutes and availability.
   - Helps: Short-term transfer and chip decisions; captaincy safety checks.

6. Betting markets / Odds feeds
   - Data: Implied probabilities, goal markets.
   - Why: Often aggregate crowd knowledge about likely outcomes.
   - Helps: Adjusting expected match difficulty and predicted returns.

7. Historical FPL scoring archives
   - Data: Past seasons' points, mini-league behavior.
   - Why: Provide priors for player consistency and fixture-encoded difficulty.
   - Helps: Baseline priors for low-data players, long-term trend modelling.

8. Weather / Pitch conditions
   - Data: Matchday weather, pitch reports.
   - Why: Can modestly affect match totals and therefore attacking returns.
   - Helps: Edge-case adjustments for captain/bench decisions.

Notes on licensing and reliability
- Prefer official and public APIs for programmatic access (e.g., FPL API).
- Scraping third-party sites (FBref, Understat) may be allowed for personal use but check robots.txt and terms.
- For production, prefer licensed data (Opta / StatsBomb) for reliability and coverage.

How these sources combine for prediction
- Baseline features from FPL API (minutes, form, fixture difficulty).
- Add advanced metrics (xG/xA, shot volume) to separate signal from luck.
- Injury and rotation sources modify availability and minutes expectations.
- Market signals (odds, transfer market) provide priors for sudden changes.
- Aggregate all into a time-series feature store; train models that predict next-game expected points and minutes.
