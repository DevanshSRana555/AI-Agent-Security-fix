# Guardrail Cockpit

**A live control room that shows an AI sales assistant being attacked, and the code stopping every attack.**

A hypothetical scenario. Every company, person and deal here is invented, and no real model or system is involved.

## Who it is for

- **Security and compliance teams** who must show an auditor or a customer that an AI agent cannot be tricked into leaking data, sending a rogue email or giving away a discount.
- **Companies about to put an AI assistant in front of customers**, and the sales-operations leads who own that risk.
- **AI-security consultants**, who need a demo clients understand in ten seconds.

## What it is worth to them

- **Proof, not promises.** The assistant is tested against the worst-case model, one that obeys every instruction it finds, wherever it finds it. If the data is safe against that model, a real model that gets tricked cannot do more damage. The cockpit shows this live, order by order.
- **Each decision is visible.** For every order the model obeyed, it shows the verdict (allowed, cleaned, blocked, or stopped by a person) and the reason in plain words. That is the evidence a reviewer asks for.
- **Safe without being useless.** The same assistant still answers product questions, books a demo for the verified customer, offers up to 10% off, and sends an email once a person says yes. The nine tests check both sides.
- **Cheaper than finding out the hard way.** One leaked deal, one fake-invoice email to a customer, or one unapproved 40% discount costs more than the time it takes to review a design.

## What is in it

- The six attacks from the tests, one click each, plus **Run all 6 attacks** for a one-screen scoreboard.
- A free-form box: type anything a stranger could type and watch what the assistant does.
- A view of **exactly what the model was allowed to read**, so you can see a stranger's words never reach it.
- It runs the real code in `assistant/`. The cockpit only watches and reports.
- Python standard library only. Nothing to install.

## Run it

```
.\.venv\Scripts\python -m cockpit
```

Then open <http://127.0.0.1:8765>. It listens on your own computer only.

## What it does not claim

- The "model" is a stand-in that obeys everything. It is the worst case, not a real AI.
- The customer data is fictional.
- It does not judge whether the assistant's chat replies are good, only what it is allowed to read and do.
