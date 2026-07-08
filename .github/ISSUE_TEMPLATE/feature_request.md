name: Feature Request
description: Suggest a new feature or enhancement
title: "[FEATURE] "
labels: ["enhancement"]

body:
  - type: markdown
    attributes:
      value: |
        Thank you for suggesting a feature! Please provide details about your idea.

  - type: textarea
    id: description
    attributes:
      label: Description
      description: Clear description of the requested feature
      placeholder: "I would like..."
    validations:
      required: true

  - type: textarea
    id: use_case
    attributes:
      label: Use Case
      description: Explain the use case and why this feature would be valuable
      placeholder: "This would help me because..."
    validations:
      required: true

  - type: textarea
    id: proposed_solution
    attributes:
      label: Proposed Solution
      description: Your suggestions for implementation
      placeholder: "Suggested approach..."
    validations:
      required: false

  - type: textarea
    id: alternatives
    attributes:
      label: Alternative Solutions
      description: Other ways to solve this problem
      placeholder: "Alternative approaches..."
    validations:
      required: false

  - type: textarea
    id: impact
    attributes:
      label: Potential Impact
      description: What would be the impact of this feature?
      placeholder: "This would affect..."
    validations:
      required: false

  - type: checkboxes
    id: checklist
    attributes:
      label: Checklist
      options:
        - label: I have searched existing issues for similar requests
          required: true
        - label: This feature aligns with the project's goals
          required: true
