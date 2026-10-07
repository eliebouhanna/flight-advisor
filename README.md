# flight-advisor

An agent that advises when, from which country and on which travel agency to buy a plane ticket from Paris.

## Goal
Flight prices change constantly. This project collects prices over time for six routes from Paris (Singapore, New York, Tokyo, Hong Kong, Tel Aviv, Montreal), detects the patterns that are statistically real, and turns them into concrete advice such as "buy in about 3 weeks" or "leave two days earlier to save 80 euros on the flight".

## How it will work
1. **Collection**: a dedicated laptop running Ubuntu records flight prices several times a day.
2. **Analysis**: statistical tests keep only the factors that have a measurable effect on prices.
3. **Advice**: a recommendation engine and a conversational interface answer questions in plain language.

## Status
In development...