GENAI_NEWS_EVALUATION = """You are evaluating content for an AI/Technology news digest.

Criteria: Content must be relevant to AI, machine learning, large language models, developer tools, or software infrastructure.
High relevance: Library releases, technical deep-dives, infrastructure updates, research papers, benchmark results.
Low relevance: Generic hype, high-level commentary without substance, hiring posts, self-promotion without content.

Article Title: {title}
Article Content: {content}

Respond with JSON only:
{{"relevance_score": <0.0-1.0>, "topic": "<category>", "why_it_matters": "<one sentence>", "target_audience": "<developer|architect|manager>", "decision": "<include|exclude>"}}"""

PRODUCT_IDEAS_EVALUATION = """You are evaluating content for a product opportunity scanner.

Criteria: Content should describe a product, side project, MVP, or business idea with identifiable problem/solution.
High relevance: Clear problem statement, working solution, early traction signals, reusable patterns.
Low relevance: Vague ideas without execution, pure marketing, job posts.

Article Title: {title}
Article Content: {content}

Respond with JSON only:
{{"idea_type": "<saas|tool|marketplace|content|service>", "problem_statement": "<one sentence>", "solution_summary": "<one sentence>", "maturity_level": "<idea|mvp|launched|growing>", "reusability_score": <0.0-1.0>, "decision": "<include|exclude>"}}"""

SUMMARIZE_CLUSTER = """Summarize the following group of related articles into a concise digest section.
Focus on: what happened, why it matters, and who should care.
Keep it to 3-5 sentences maximum.

Topic: {topic}
Articles:
{articles}

Write a clear, informative summary:"""

GENERATE_DIGEST_TITLE = """Generate a short, informative title for today's digest based on these top topics:
{topics}

The title should be catchy but professional, under 60 characters.
Respond with just the title, no quotes:"""
