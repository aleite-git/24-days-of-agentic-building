from schemas import ResearchPlan



def execute_plan(client, model,plan: ResearchPlan):

    questions = sorted(plan.questions,
                       key=lambda q: q.priority)


    print(f"\n--- EXECUTING RESEARCH PLAN FOR OBJECTIVE: {plan.objective} ---")
    results = []

    for question in questions:
        print (f"\nExecuting question {question.priority}")
        #print(f"\nQuestion: {question.question}")
        #print(f"\nRationale: {question.rationale}")
        
        response = client.responses.create(
            model=model,
            instructions=(
                "You are a research assistant. "
                "Answer the specific research question"
                "in the context of the overall objective."
                "Acknowledge uncertainty where appropriate."
            ),
            input=(
                f"Overall objective: {plan.objective}\n"
                f"Research question: {question.question}\n"
                f"Rationale: {question.rationale}"
            )
        )

        #print("\n--- ANSWER ---")
        #print(response.output_text)
        results.append({
            "question": question.question,
            "priority": question.priority,
            "answer": response.output_text
        })

    return results