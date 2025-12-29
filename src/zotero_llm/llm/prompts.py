"""Prompt templates for academic paper analysis."""

from typing import Dict, List, Optional


# Default prompts for paper analysis
DEFAULT_PAPER_ANALYSIS_PROMPT = """
You are an expert academic paper analyzer. Please analyze the provided academic paper and extract the following information:

1. Research Question/Problem: What is the main research question or problem being addressed?
2. Methodology: What methods or approaches are used in the research?
3. Key Findings: What are the main results or findings?
4. Contributions: What are the key contributions to the field?
5. Limitations: What limitations does the paper acknowledge or what limitations do you identify?
6. Future Work: What future research directions are suggested?

Please provide a comprehensive analysis in a structured format.
"""

DEFAULT_SUMMARY_PROMPT = """
Please provide a concise summary of this academic paper, including:
- The main research question
- The approach/methodology
- Key findings
- Significance of the work

Keep the summary clear and accessible to researchers in related fields.
"""

DEFAULT_KEY_CONCEPTS_PROMPT = """
Identify and explain the key concepts, techniques, and terms introduced or used in this academic paper.
For each concept, provide:
- A brief definition
- How it's used in the context of this paper
- Its significance to the research

List 5-10 of the most important concepts.
"""

DEFAULT_METHODOLOGY_PROMPT = """
Analyze the methodology section of this paper in detail:
- What research methods are employed?
- What datasets or materials are used?
- What experimental setup or procedures are followed?
- How are results validated or evaluated?

Provide a clear breakdown of the methodological approach.
"""

DEFAULT_FIGURES_ANALYSIS_PROMPT = """
Analyze the figures and visual content in this paper:
- What does each figure illustrate?
- What are the key takeaways from the visual data?
- How do the figures support the paper's arguments?

Provide insights that complement the textual analysis.
"""


class PromptTemplate:
    """
    Template for generating customized analysis prompts.

    Allows for flexible prompt construction with variable substitution
    and optional sections.
    """

    def __init__(self, base_template: str):
        """
        Initialize the prompt template.

        Args:
            base_template: The base prompt text, possibly with {variables}
        """
        self.base_template = base_template

    def format(self, **kwargs) -> str:
        """
        Format the template with provided variables.

        Args:
            **kwargs: Variables to substitute in the template

        Returns:
            Formatted prompt string
        """
        return self.base_template.format(**kwargs)

    def add_context(self, context: str) -> str:
        """
        Add additional context to the base template.

        Args:
            context: Additional context to prepend to the prompt

        Returns:
            Prompt with added context
        """
        return f"{context}\n\n{self.base_template}"


def get_analysis_prompt(
    task: str = "comprehensive",
    custom_instructions: Optional[str] = None,
    focus_areas: Optional[List[str]] = None
) -> str:
    """
    Get an analysis prompt for a specific task.

    Args:
        task: Type of analysis ("comprehensive", "summary", "concepts",
              "methodology", "figures")
        custom_instructions: Optional custom instructions to add
        focus_areas: Optional list of specific areas to focus on

    Returns:
        Formatted prompt string
    """
    # Select base prompt
    prompt_map = {
        "comprehensive": DEFAULT_PAPER_ANALYSIS_PROMPT,
        "summary": DEFAULT_SUMMARY_PROMPT,
        "concepts": DEFAULT_KEY_CONCEPTS_PROMPT,
        "methodology": DEFAULT_METHODOLOGY_PROMPT,
        "figures": DEFAULT_FIGURES_ANALYSIS_PROMPT,
    }

    base_prompt = prompt_map.get(task, DEFAULT_PAPER_ANALYSIS_PROMPT)

    # Add focus areas if specified
    if focus_areas:
        focus_text = "\n\nPlease pay special attention to:\n"
        for area in focus_areas:
            focus_text += f"- {area}\n"
        base_prompt += focus_text

    # Add custom instructions if specified
    if custom_instructions:
        base_prompt += f"\n\nAdditional instructions:\n{custom_instructions}"

    return base_prompt


def get_multimodal_prompt(
    task: str = "comprehensive",
    include_figures: bool = True,
    custom_instructions: Optional[str] = None
) -> str:
    """
    Get a multimodal analysis prompt for analyzing text and images together.

    Args:
        task: Type of analysis
        include_figures: Whether to include figure analysis instructions
        custom_instructions: Optional custom instructions

    Returns:
        Formatted multimodal prompt string
    """
    base_prompt = get_analysis_prompt(task=task, custom_instructions=None)

    if include_figures:
        base_prompt += "\n\n" + DEFAULT_FIGURES_ANALYSIS_PROMPT

    if custom_instructions:
        base_prompt += f"\n\nAdditional instructions:\n{custom_instructions}"

    return base_prompt


def create_custom_prompt(
    objective: str,
    instructions: List[str],
    output_format: Optional[str] = None,
    examples: Optional[List[str]] = None
) -> str:
    """
    Create a custom prompt from components.

    Args:
        objective: The main objective of the analysis
        instructions: List of specific instructions
        output_format: Optional description of desired output format
        examples: Optional examples to include

    Returns:
        Constructed custom prompt
    """
    prompt = f"Objective: {objective}\n\n"

    prompt += "Instructions:\n"
    for i, instruction in enumerate(instructions, 1):
        prompt += f"{i}. {instruction}\n"

    if output_format:
        prompt += f"\nOutput Format:\n{output_format}\n"

    if examples:
        prompt += "\nExamples:\n"
        for example in examples:
            prompt += f"- {example}\n"

    return prompt


# Preset prompt templates for common tasks
PROMPTS = {
    "comprehensive": DEFAULT_PAPER_ANALYSIS_PROMPT,
    "summary": DEFAULT_SUMMARY_PROMPT,
    "concepts": DEFAULT_KEY_CONCEPTS_PROMPT,
    "methodology": DEFAULT_METHODOLOGY_PROMPT,
    "figures": DEFAULT_FIGURES_ANALYSIS_PROMPT,
}


def get_prompt(prompt_name: str) -> str:
    """
    Get a preset prompt by name.

    Args:
        prompt_name: Name of the preset prompt

    Returns:
        The prompt text

    Raises:
        KeyError: If the prompt name is not found
    """
    if prompt_name not in PROMPTS:
        raise KeyError(
            f"Unknown prompt: {prompt_name}. "
            f"Available prompts: {', '.join(PROMPTS.keys())}"
        )
    return PROMPTS[prompt_name]
