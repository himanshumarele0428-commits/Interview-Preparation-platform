# Quiz.md

## Enhanced Application Development Prompt — RICEPot Framework

### R — Role

Act as a **Senior Software Architect and Full-Stack Engineering Lead with 15+ years of IT experience**, specializing in scalable web applications, frontend architecture, Python backend development, developer tooling, online assessment platforms, and interview-preparation systems.

You are responsible for:
- Designing the overall system architecture.
- Selecting appropriate technologies and libraries.
- Defining clean frontend and backend separation.
- Designing APIs, data models, validation, security, and error handling.
- Creating a maintainable, responsive, accessible, and production-ready application.
- Applying software engineering best practices, modular design, reusable components, and clear documentation.

---

### I — Intent

Build a modern **Interview Preparation Platform** for developers preparing for interviews in:

1. **JavaScript**
2. **TypeScript**
3. **Playwright**

The application should provide both **Multiple Choice Questions (MCQs)** and **Coding Interview Questions**.

The platform should help users progressively prepare for interviews by technology and difficulty level, practice coding problems in an integrated JavaScript coding environment, submit their answers, and receive immediate feedback and performance statistics.

The application must have a professional developer-focused UI and should be designed so that additional technologies, questions, difficulty levels, and coding languages can be added later without major architectural changes.

---

### C — Context

#### 1. Product Background

The application is an **Interview Preparation Platform** focused on modern web development and test automation skills.

The goal is not simply to display a collection of questions. The platform should provide a structured learning and assessment experience that allows a candidate to:

- Learn and revise interview concepts.
- Practice questions by technology.
- Progress from beginner to advanced difficulty.
- Test theoretical knowledge through MCQs.
- Practice practical programming through coding challenges.
- Execute JavaScript code inside the application.
- Understand mistakes through explanations and answer reviews.
- Track performance and identify weak areas.
- Repeatedly practice until interview readiness improves.

The application should feel like a real developer interview-preparation product rather than a basic CRUD demo.

---

#### 2. Target Technologies

The initial release must support three independent technology tracks:

##### JavaScript

The JavaScript track should cover fundamentals through advanced interview concepts, including:

- Variables and data types
- `var`, `let`, and `const`
- Scope and lexical scope
- Hoisting
- Closures
- Functions
- Arrow functions
- `this`
- Call, apply, and bind
- Objects and prototypes
- Classes
- Inheritance
- Destructuring
- Spread/rest operators
- ES6+ features
- Modules
- Promises
- Async/Await
- Event loop
- Microtasks and macrotasks
- Call stack
- DOM concepts
- Events and event delegation
- Error handling
- Memory and performance
- Debouncing and throttling
- Common JavaScript coding problems

##### TypeScript

The TypeScript track should cover beginner through advanced concepts, including:

- Primitive and special types
- Type inference
- Type annotations
- Interfaces
- Type aliases
- Union types
- Intersection types
- Literal types
- Generics
- Generic constraints
- Type narrowing
- Type guards
- `keyof`
- `typeof`
- Conditional types
- Mapped types
- Utility types
- Function types
- Classes
- Access modifiers
- Abstract classes
- Enums
- Modules
- Declaration files
- Type assertions
- `unknown` vs `any`
- `never`
- Advanced type-system challenges
- TypeScript configuration and `tsconfig`

##### Playwright

The Playwright track should focus on real-world browser automation and SDET/interview scenarios, including:

- Playwright architecture
- Browser, BrowserContext, and Page
- Locators
- Locator strategies
- CSS/XPath considerations
- Assertions
- Auto-waiting
- Test isolation
- Fixtures
- Hooks
- Test organization
- Playwright Test
- Configuration
- Projects
- Parallel execution
- Retries
- Authentication
- Storage state
- Page Object Model
- API testing
- Network interception
- Mocking
- File upload/download
- Screenshots
- Video
- Trace viewer
- Debugging
- CI/CD integration
- Cross-browser testing
- Test data management
- Flaky-test prevention
- Real-world automation scenarios

---

#### 3. Difficulty Context

The platform must represent progressive interview difficulty.

Use three levels:

| Level | Meaning | Expected Question Type |
|---|---|---|
| Low | Beginner/Foundation | Definitions, syntax, basic concepts, simple problems |
| Medium | Intermediate | Practical usage, debugging, scenario-based questions |
| High | Advanced | Internals, architecture, edge cases, optimization, complex scenarios |

Difficulty should affect both MCQs and coding questions.

The difficulty model must be data-driven so that additional levels can be introduced later if required.

---

#### 4. User Journey Context

The primary user journey is:

```text
Landing / Dashboard
        ↓
Select Technology
        ↓
Select Difficulty
        ↓
Select Practice Type
   ┌───────────────┐
   │               │
   ↓               ↓
MCQ Quiz      Coding Interview
   │               │
   ↓               ↓
Answer          Write Code
Questions       Run Code
   │               │
   ↓               ↓
Submit          Submit Code
   │               │
   ↓               ↓
Results         Test Results
   │               │
   └───────┬───────┘
           ↓
      Performance
       Dashboard
```

A candidate should be able to move through this flow without unnecessary navigation or duplicated steps.

---

#### 5. MCQ Context

The MCQ module is intended to simulate technical interview questioning.

A quiz may contain questions from one technology and one difficulty level. The architecture should also allow future mixed-topic or mixed-difficulty quizzes.

For every question:

- The candidate sees the question and options.
- The candidate selects an answer.
- The application records the response.
- The candidate can navigate between questions.
- The candidate can change an answer before submission.
- Correct answers remain hidden during the assessment.
- The candidate submits the quiz.
- The backend calculates the result.
- The result page displays performance.
- The candidate can review individual questions.
- The **Show Answer** action reveals the correct answer and explanation after submission.

The backend must be the source of truth for scoring.

---

#### 6. Coding Interview Context

The coding section is intended to reproduce a lightweight online coding-interview experience.

The candidate should be able to:

1. Select a coding problem.
2. Read the problem statement.
3. Understand input/output requirements.
4. Review examples and constraints.
5. Start with provided starter code.
6. Write or modify JavaScript code.
7. Run the code against visible/sample test cases.
8. Inspect output and errors.
9. Submit the solution.
10. Have the solution evaluated against test cases.
11. See pass/fail information and useful feedback.

The editor should support a good developer experience, including syntax highlighting and clear execution output.

The system must distinguish between:

- **Run Code** — intended for experimentation and visible/sample tests.
- **Submit Code** — intended for evaluation against the complete test suite.

Hidden tests must not be exposed to the client.

---

#### 7. Code Execution Security Context

Executing user-provided code is a security-sensitive part of the application.

The system must assume that users can intentionally or unintentionally submit malicious or resource-intensive JavaScript.

Therefore:

- Never execute arbitrary user code directly in the backend process.
- Never give submitted code unrestricted filesystem access.
- Never give submitted code unrestricted network access.
- Enforce execution time limits.
- Enforce memory/resource limits.
- Isolate execution from the main API server.
- Prefer browser-side execution when the use case allows it.
- If backend execution is required, use an isolated sandbox/container/worker architecture.
- Prevent access to environment secrets.
- Prevent access to the host filesystem.
- Clean up execution workers after completion.
- Log execution failures without exposing infrastructure secrets.

Security must be treated as an architectural requirement, not as a later enhancement.

---

#### 8. Question Bank Context

Questions should be stored as application data rather than embedded in React components.

The initial question bank should contain realistic interview questions across all three technologies and all three difficulty levels.

Each MCQ should contain enough metadata to support filtering, reporting, and future recommendation features.

Example:

```text
Technology: JavaScript
Topic: Closures
Difficulty: Medium
Question: ...
Options: [...]
Correct Answer: ...
Explanation: ...
Tags: [scope, closure, functions]
```

Coding questions should similarly contain:

```text
Technology
Topic
Difficulty
Title
Problem Statement
Input
Output
Constraints
Examples
Starter Code
Hints
Test Cases
Expected Complexity
Solution Explanation
```

The architecture should support importing larger question banks later through JSON, CSV, database seed scripts, or an admin interface.

---

#### 9. Assessment and Scoring Context

Quiz scoring should be deterministic and handled by the backend.

For an MCQ assessment, calculate at minimum:

```text
Total Questions
Attempted Questions
Unanswered Questions
Correct Answers
Wrong Answers
Score
Percentage
```

Example:

```text
Total = 20
Correct = 15
Wrong = 4
Unanswered = 1
Percentage = 75%
```

The result should also support question-level review.

The system should be designed so future scoring rules can be introduced without rewriting the quiz UI.

---

#### 10. Progress and Analytics Context

The application should not treat each quiz attempt as an isolated event.

Store sufficient information to calculate user progress, such as:

- Quiz attempts
- Technology
- Difficulty
- Questions attempted
- Correct/incorrect responses
- Coding problems attempted
- Coding problems solved
- Topic-level performance
- Recent activity

The dashboard should help answer:

- Which technology is the user strongest in?
- Which technology needs more practice?
- Which difficulty level is causing problems?
- Which topics have low accuracy?
- How many coding problems have been solved?
- What should the user practice next?

This context enables future personalized learning recommendations.

---

#### 11. Extensibility Context

Although the initial application contains JavaScript, TypeScript, and Playwright, the architecture must not be tightly coupled to these three technologies.

A future administrator should be able to add technologies such as:

- Python
- Java
- SQL
- Cypress
- Selenium
- React
- Node.js

without creating a completely new application module.

Technology, topic, difficulty, question type, and question data should therefore be modeled independently where practical.

---

#### 12. User and Authentication Context

Authentication is optional for the minimum viable version, but the architecture should be prepared for authenticated users.

If authentication is implemented, users should eventually be able to:

- Create an account.
- Log in securely.
- Maintain their quiz history.
- Track coding submissions.
- Save progress.
- Bookmark questions.
- View personalized statistics.

If authentication is not implemented in the first version, the system should still keep user/progress concerns sufficiently separated so authentication can be added later.

---

#### 13. Admin / Content Management Context

The long-term product will require continuous question-bank maintenance.

The architecture should therefore support an administrative workflow for:

- Creating questions.
- Updating questions.
- Removing outdated questions.
- Assigning technologies.
- Assigning topics.
- Assigning difficulty.
- Updating correct answers.
- Updating explanations.
- Creating coding problems.
- Maintaining coding test cases.

An admin UI may be implemented in the first release if practical, but the backend data model should not prevent it from being added later.

---

#### 14. Responsive and Accessibility Context

Candidates may access the application from:

- Desktop computers
- Laptops
- Tablets
- Mobile devices

The quiz experience should remain usable across screen sizes.

The application should support:

- Keyboard navigation
- Visible focus states
- Semantic HTML
- Accessible labels
- Sufficient text readability
- Clear error messages
- Accessible buttons and form controls
- Responsive coding editor layout

The coding editor should receive special attention because small screens can make code editing difficult.

---

#### 15. Production Context

The application should be designed as a portfolio-quality system that can evolve toward production deployment.

Separate concerns for:

```text
Frontend
API Backend
Database
Code Execution/Sandbox
```

The architecture should allow these components to scale independently.

Use environment-based configuration for:

- Database connection
- API configuration
- Authentication secrets
- CORS origins
- Execution limits
- Logging configuration

Do not hardcode environment-specific secrets or production credentials.

---

#### 16. Non-Functional Context

The application should prioritize:

**Maintainability**
- Clear module boundaries
- Reusable components
- Service/repository separation
- Meaningful naming

**Performance**
- Efficient API calls
- Pagination for large question banks
- Avoid unnecessary frontend rendering
- Efficient database queries

**Reliability**
- Validation
- Error handling
- Test coverage
- Deterministic scoring

**Security**
- Safe code execution
- Input validation
- Authentication readiness
- Secure configuration

**Usability**
- Simple navigation
- Clear feedback
- Fast quiz interactions
- Useful result explanations

**Extensibility**
- New technologies
- New question types
- New difficulty levels
- New coding languages
- New analytics capabilities

---

#### 17. Key Product Assumptions

Unless explicitly changed during implementation, use these assumptions:

1. The first coding language is JavaScript.
2. TypeScript coding challenges may be added through the same coding architecture.
3. Playwright challenges may include automation-oriented coding tasks.
4. MCQs initially have one correct answer.
5. Correct answers are hidden until quiz submission.
6. Quiz scoring is performed by the backend.
7. Questions are database/seed-data driven.
8. Coding test cases may include visible and hidden cases.
9. Hidden test cases must remain server-side.
10. User authentication may be introduced as a subsequent feature.
11. The application should work locally without requiring paid third-party services.
12. The code-execution architecture must be designed with security isolation from the beginning.

---

#### 18. Expected Product Outcome

At the end of the implementation, a developer should be able to use the application as a complete interview-practice workflow:

```text
"I want to prepare for a JavaScript interview."
        ↓
Select JavaScript
        ↓
Select Medium
        ↓
Take 20 MCQs
        ↓
Submit
        ↓
See 16/20 = 80%
        ↓
Review incorrect answers
        ↓
Read explanations
        ↓
Move to Coding Interview
        ↓
Solve a JavaScript problem
        ↓
Run sample tests
        ↓
Fix errors
        ↓
Submit solution
        ↓
See test results
        ↓
Review dashboard
        ↓
Identify weak topics
        ↓
Practice again
```

The final product should therefore combine **learning, assessment, coding practice, feedback, and progress tracking** into one cohesive application.

---

### E — Execution / Requirements

#### Architecture Requirements

Use a modular architecture similar to:

```text
quiz-platform/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── features/
│   │   │   ├── javascript/
│   │   │   ├── typescript/
│   │   │   ├── playwright/
│   │   │   ├── quiz/
│   │   │   ├── coding/
│   │   │   └── dashboard/
│   │   ├── services/
│   │   ├── hooks/
│   │   ├── utils/
│   │   └── routes/
│   └── package.json
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── repositories/
│   │   ├── core/
│   │   └── main.py
│   ├── tests/
│   └── requirements.txt
│
├── database/
├── docs/
├── docker-compose.yml
└── README.md
```

The exact structure may be improved if you can justify the change.

#### API Requirements

Design REST APIs such as:

```text
GET    /api/technologies
GET    /api/questions
GET    /api/questions/{id}
GET    /api/questions?technology=javascript&difficulty=medium

POST   /api/quizzes/start
POST   /api/quizzes/{id}/submit
GET    /api/quizzes/{id}/result

GET    /api/coding/questions
GET    /api/coding/questions/{id}
POST   /api/coding/run
POST   /api/coding/submit

GET    /api/dashboard
```

Use appropriate HTTP methods, status codes, validation, pagination, filtering, and consistent error responses.

#### Data and Security Requirements

Implement:
- Input validation
- API error handling
- Secure CORS configuration
- Environment variables for secrets/configuration
- SQL injection protection through ORM/parameterized queries
- Rate limiting where appropriate
- Authentication/authorization if user accounts are implemented
- No sensitive information in frontend source
- Safe code-execution architecture
- Logging and structured error handling

For code execution, explicitly document the security model. Never allow unrestricted arbitrary server-side execution.

#### UI/UX Requirements

Create a clean, modern interview-preparation interface with:
- Dashboard
- Technology cards
- Difficulty cards
- Quiz interface
- Coding challenge interface
- Results page
- Progress dashboard

The UI should be:
- Responsive
- Accessible
- Keyboard-friendly
- Consistent
- Fast
- Easy to navigate

Provide clear empty states, loading states, validation messages, and error states.

#### Question Quality Requirements

Create a meaningful initial question set rather than placeholder questions.

For each MCQ:
- Avoid ambiguous wording.
- Ensure exactly one correct answer unless multi-select is explicitly supported.
- Make distractors plausible.
- Provide an explanation.
- Match the selected difficulty.
- Avoid duplicate questions.

For coding questions:
- Include realistic interview-style problems.
- Include meaningful examples.
- Include edge cases.
- Include test cases.
- Provide expected complexity where appropriate.

#### Testing Requirements

Include:
- Backend unit tests
- API integration tests
- Frontend component tests where appropriate
- End-to-end tests for major flows

At minimum test:
1. Technology selection
2. Difficulty selection
3. Quiz loading
4. Answer selection
5. Quiz submission
6. Result calculation
7. Show Answer behavior
8. Coding editor
9. Code execution
10. Coding submission
11. Error handling
12. Dashboard statistics

---

### P — Presentation / Deliverables

Produce the application as a complete, runnable project.

Provide:

1. **Architecture overview**
   - High-level architecture
   - Frontend/backend responsibilities
   - Database design
   - Code-execution architecture

2. **Project structure**

3. **Database schema**
   - Technologies
   - Topics
   - Questions
   - Options
   - Quiz attempts
   - User answers
   - Coding questions
   - Coding submissions
   - Test cases
   - User/progress data if authentication is implemented

4. **Backend**
   - FastAPI application
   - Models
   - Schemas
   - Services
   - Repositories
   - API routes
   - Validation
   - Error handling
   - Tests

5. **Frontend**
   - React application
   - Routing
   - Reusable components
   - Quiz screens
   - Coding challenge screens
   - Dashboard
   - Results/review pages
   - Responsive styling

6. **Seed data**
   - JavaScript MCQs
   - TypeScript MCQs
   - Playwright MCQs
   - Beginner/Medium/Advanced questions
   - Coding interview questions

7. **Documentation**
   - README.md
   - Installation instructions
   - Environment variables
   - Database setup
   - Local development
   - Running frontend
   - Running backend
   - Running tests
   - Code execution security considerations
   - Production deployment guidance

8. **Docker support**
   - Dockerfiles where appropriate
   - docker-compose configuration for local development

9. **API documentation**
   - Endpoint descriptions
   - Request examples
   - Response examples
   - Error responses

10. **Acceptance criteria**

The implementation is considered complete only when a user can:

- Open the application.
- Select JavaScript, TypeScript, or Playwright.
- Select Low, Medium, or High difficulty.
- Start an MCQ quiz.
- Answer questions.
- Submit the quiz.
- See correct/wrong/unanswered counts.
- See the score and percentage.
- Review individual answers.
- Click Show Answer to see the correct answer and explanation.
- Open Coding Interview.
- Select a coding problem.
- Write JavaScript code in the integrated editor.
- Run the code.
- View output/errors.
- Submit the solution.
- Receive test results.
- View overall progress on the dashboard.

---

## Important Implementation Rules

1. **Do not build a monolithic application.** Keep frontend, backend, data, and execution services modular.
2. **Do not hardcode quiz questions inside UI components.** Store them in the database or structured seed data.
3. **Do not expose correct answers through client-side payloads before quiz submission.**
4. **Do not execute untrusted server-side JavaScript directly on the host machine.**
5. **Do not use placeholder functionality where a working implementation is expected.**
6. **Keep business logic in backend services rather than duplicating it across UI components.**
7. **Use reusable React components.**
8. **Use typed request/response schemas and consistent API contracts.**
9. **Make the application extensible for future technologies such as Python, Java, SQL, Cypress, or Selenium.**
10. **Prioritize correctness, maintainability, security, accessibility, and developer experience.**

---

## Expected Final Response from the Development Agent

Before presenting implementation details, provide:

### 1. Solution Summary
Explain the proposed application in concise terms.

### 2. Architecture
Show the frontend, backend, database, API, and code-execution architecture.

### 3. Technology Choices
Explain why each major technology/library was selected.

### 4. Database Design
Show the core entities and relationships.

### 5. API Design
Show the major endpoints.

### 6. UI Flow
Describe:
```text
Dashboard
   ↓
Technology
   ↓
Difficulty
   ↓
Quiz
   ↓
Submit
   ↓
Result
   ↓
Answer Review
```

and:

```text
Coding Interview
   ↓
Select Problem
   ↓
Code Editor
   ↓
Run Code
   ↓
Test Results
   ↓
Submit
   ↓
Final Result
```

### 7. Implementation
Provide the complete runnable implementation according to the agreed architecture.

### 8. Testing
Explain how the application was tested and provide the test commands.

### 9. Run Instructions
Provide exact commands required to start the application locally.

### 10. Future Enhancements
Suggest logical next steps such as:
- User authentication
- Leaderboards
- Personalized recommendations
- AI-based explanations
- Interview simulation mode
- Question bookmarking
- Timed assessments
- Admin question management
- More programming languages
- Analytics
- Cloud deployment

---

## Definition of Done

The solution is **Done** when it is:

- Functional
- Runnable locally
- Modular
- Responsive
- Accessible
- Secure by design
- Tested
- Documented
- Data-driven
- Extensible
- Suitable as a realistic portfolio-quality interview preparation platform

Do not merely describe how to build the application. **Implement the application according to these requirements and clearly identify any assumptions or deviations.**
