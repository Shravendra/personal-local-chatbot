name: Question
description: Ask a question about the project
title: "[QUESTION] "
labels: ["question"]

body:
  - type: markdown
    attributes:
      value: |
        Have a question? Check the README and existing issues first!

  - type: textarea
    id: question
    attributes:
      label: Your Question
      description: What would you like to know?
      placeholder: "I'm wondering about..."
    validations:
      required: true

  - type: textarea
    id: context
    attributes:
      label: Context
      description: Provide relevant context about your question
      placeholder: "I'm trying to..."
    validations:
      required: false

  - type: textarea
    id: tried
    attributes:
      label: What Have You Already Tried?
      description: Share any troubleshooting steps you've taken
      placeholder: "I have already..."
    validations:
      required: false

  - type: checkboxes
    id: checklist
    attributes:
      label: Checklist
      options:
        - label: I have read the README
          required: true
        - label: I have checked the troubleshooting section
          required: true
        - label: I have searched existing issues
          required: true
