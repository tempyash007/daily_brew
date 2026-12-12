# AI notes

1. The first BM25 version handled `cold brew kitne din chalega?` poorly and ranked unrelated entries. I caught it in the retrieval-only check and added a small Hinglish query expansion.

2. The first order-status regex missed natural phrases like “where my order is?” and “my order is late”. I caught this while checking the evaluation questions and expanded the regex.

3. One pytest expected the delayed orders in the wrong order. The SQL was correctly sorting oldest first, so I fixed the test expectation instead of changing the query.

I decided to keep Part C as a read-only support prototype with editable replies and a Copy button. I did not add real message sending or authentication because they were outside the assignment scope and would make the demo harder to explain.
