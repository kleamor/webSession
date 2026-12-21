-- For a fresh database only. This resets all catalog and user records.
TRUNCATE users, enrollments, students, courses RESTART IDENTITY CASCADE;

INSERT INTO courses (id, title, description, credits, is_elective, likes, level) VALUES
  ('modern-frontend', 'Modern Frontend: React & Next.js', 'React 19, Server Components, and the App Router.', 5, false, 24, 'intermediate'),
  ('backend-fastapi', 'Backend Foundations: FastAPI', 'Async REST APIs in Python with FastAPI and Pydantic.', 5, false, 19, 'intermediate'),
  ('databases-postgresql', 'Relational Databases: PostgreSQL', 'Schemas, SQLAlchemy, and migrations with Alembic.', 5, false, 15, 'intermediate'),
  ('api-design', 'API Design: REST vs GraphQL', 'Comparing REST and GraphQL in one hands-on project.', 4, true, 11, 'advanced'),
  ('web-security', 'Web Security Essentials', 'JWT/OAuth2, XSS, CSRF, and SQL injection defense.', 4, false, 21, 'advanced'),
  ('ai-integration', 'AI/LLM Integration', 'LLM features in an app via the OpenAI API.', 5, true, 32, 'advanced'),
  ('python-basics', 'Python Basics', 'Syntax, data types and functions.', 4, false, 9, 'beginner'),
  ('git-teamwork', 'Git and Teamwork', 'Branches, pull requests and code review.', 3, true, 7, 'beginner'),
  ('html-css', 'HTML and CSS', 'Semantic markup and responsive layout.', 4, false, 8, 'beginner'),
  ('docker-intro', 'Docker Essentials', 'Images, containers and Compose.', 4, true, 12, 'intermediate'),
  ('testing-basics', 'Software Testing', 'Unit and integration tests.', 3, true, 6, 'beginner'),
  ('ux-design', 'UX Design', 'Research, prototypes and usability.', 3, true, 5, 'beginner');

INSERT INTO students (name, email) VALUES
  ('Aigerim Sadykova', 'aigerim@example.com'),
  ('Daniyar Bekov', 'daniyar@example.com'),
  ('Asel Omarova', 'asel@example.com'),
  ('Timur Ahmetov', 'timur@example.com'),
  ('Dana Serikova', 'dana@example.com'),
  ('Arman Kassym', 'arman@example.com'),
  ('Madina Ospanova', 'madina@example.com'),
  ('Ruslan Iskakov', 'ruslan@example.com');

INSERT INTO enrollments (course_id, student_id) VALUES
  ('modern-frontend', 1),
  ('ai-integration', 1),
  ('modern-frontend', 2),
  ('backend-fastapi', 2),
  ('ai-integration', 2),
  ('ai-integration', 3);
