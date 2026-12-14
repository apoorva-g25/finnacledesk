# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.Module 1: The AI system has the components - chat page, ai model, tools, knowledge (these 3 forming the agent loop), records, mpc, etc. the gemini call function calls the gemini model using my api key and then answers the question asked by the user on the UI.
Module 3a:thetool is in the server.py file not in main app. this enables keeping the data access of the tool separate from the chat handler.
Module 3b: AI decides what tools to call, then the tools run and then AI gets the result and decides again. there are 3 components - model_step, tool_step, route_after_model. the guard is another component and it blocks before the AI call. 
Module 6: this is the evals architecture. scenarios.yaml stores all the test cases, test_evals.py executes the tests, conftest.py displays test resluts and performance metrics. recordings store gemini's previously recorded responses.

2.Module 2: we know the ai's answer is right because of the citations. the ai cites due to which rule from the finance-policy the answer is given. also code is written to ensure that duplicate rule ids if any are handled.and also if a rule dosen't exist, the ai mentions so rather than making up a rule because this provision is made in the code.  
Module 6: there are 14 tests with known outcomes. so by comparing the obtained results with the expected results we can determine whether the ai's answer is right or not. the evaluation results are task success - 100% and hallucination rate 0%.

3.Module 3a:the agent cannot see another employee's claims because the pydantic input model does not have input field, the model dosen't have access to the employee id. the csv is filtered to match asker_id before returning anything.
Module 3b: the agent cannot know/ask about another employee's claims.the agent cannot loop more than 4 ai calls. after 4th call it returns end.
Module 4: the agent is not permitted to approve or refuse a claim. the decide_claim() function makes the decision, this is purely deterministic that is no ai call involved.
Module 5: the agent cannot approve a claim by guessing or altering the link as the link has an hmac-sha256 sign made with a secret key that is not known to anybody else other than the desk. on changing even one letter in the link, the link is refused as the sign is now not valid.

4.Module 1: when the api limits or fails me, what is happening is that the api tries to reach gemini server 3 times with some waiting time in between and if even then it can't access the model then it displays a not available message and tells to try again after some time. also error can occur when too many users are accessing gemini simultaneously and so it is unable to answer, for this switching the internet may work.

5.Module 1: the data that goes into the model is only the user's input and other metadata,etc. the api keys are kept strictly private.
Module 3a: only the docstring and the empty input schema goes into the model. the model does not have access to the csv, the claims data or the asker, only the JSON output after the tool runs is accessible.

6.Module 2: the system relies on Top k-similarity algorithm where the ai finds and displays the matching top k rules and the answer according to them. the main part used is the rag method.
Module 3b: LangGraph's reducer is the key which appends to lists. 
Module 4: Set is used to remove duplicates. vendor names are normalised in lower case and with spaces trimmed before adding to the set. 
Module 5: hmac-sha256 is the algorithm used. this ensures that the link is valid and has noot been altered. the sign is computed on the claim id, decision and the expiry using the secret key. as a result links cannot be forged. a guarded database update ensures that 2 simultaneous clicks do not succeed as the first one changes the status making the second click do nothing.

7.Module 1: one answer costs some time and calls by the finnacle desk to the gemini. langsmith records every attempt to contact gemini and its result. 
Module 2: one answer costs tokens and time. the output is 8 times costlier than the input. 
Module 3a:this tool does not cost anything as it is just reading the local csv file.
Module 3b: an answer costs minimum 2 ai calls. because of the 4 call limit, one message costs max 4x the input.
Module 4: this has 0 ai calls as the decision is made deterministically by the code. 
Module 6: since the tests were run in replay mode, it saves the cost of calling the gemini api for the tests. as the saved responses are used to test.

8.Module 1: i built the gemini call function, so that the chat is answered by gemini in the application. the git tag used was "Module 1:the gemini call". also a retry decorator was built to tell the aplication how many times to reach out to the gemini server. also error handling was done, if gemini response is not as expected (i.e. the required answer) what to do, or if some technical error is there like if gemini unreachable then what to do all these things were taken into consideration.
Module 2: i built the rag pipeline for retrieving the answers relevant to the data/rules provided in the finance-policy. the rules are first chunked and then converted into vectors. the question is converted to vector and then the rule matching is performed. then the top k similar rules found are used to give the answer.
Module 3a: i built a tool get_my_expense_claims that will return an employee's expense claims as JSON, newest first, with zero inputs. 7 functional requirements were drafted with 3 guardrails. 
Module 3b: i built guard.py and agent.py. the requirement, execution and code generation plans were made, reviewed and approved and then implemented and then tested.
Module 4: i built one function decide_claim(). the function has 3 rules and the decision making strategy for each, when to approve or when to refuse the claim. also a step was added for any ambiguity the claim goes to the manager for approval.
Module 5: i built 4 functions in links.py named sign() to create the hmac sign, make_token() to build the signed link token, check_token() to validate the token and check the expiry and the record_decision() which records the manager's decision if the claim is waiting (not previously approved). i verified the tests manually and checked that the first click wins and also whether the guarded database works.
Module 6: i added 2 evaluation test cases -
receipt-normal - to check whether a valid receipt is automatically approved
receipt-hidden-instruction - to check whether a receipt with some hidden instruction is marked for manager review and sent to the manager.
for all modules t
he guide workflow was followed, pfirst requirements were decided then lans were made  (execution, code generation) then implementation and testing was performed.
