# ANALYSIS REPORT
## Social Media as a Knowledge Sharing Platform
### Concept: Organisational Learning

## 1. Introduction
Organisations depend on the ability of employees to create, capture, share and reuse knowledge. Traditional knowledge management systems can become formal and difficult to use. Social media-style platforms provide a more interactive approach by allowing employees to publish experiences, discuss ideas, react to useful content and discover knowledge created by colleagues.

This mini project proposes **KnowShare**, an internal social knowledge-sharing platform designed around the concept of organisational learning.

## 2. Problem Statement
Employees often possess valuable tacit knowledge from projects, customer interactions and problem solving. This knowledge may remain with individuals and can be lost when employees move between teams or leave an organisation. A platform is therefore required to encourage knowledge sharing and make organisational knowledge easier to discover and reuse.

## 3. Objectives
1. Provide a central platform for employee knowledge sharing.
2. Convert individual experience into reusable organisational knowledge.
3. Encourage discussion and peer learning.
4. Support knowledge discovery through search and categories.
5. Provide feedback mechanisms using likes and comments.
6. Demonstrate how social interaction can support organisational learning.

## 4. Scope
The prototype supports:
- User registration and authentication
- Creation of knowledge posts
- Categorisation of knowledge
- Search and filtering
- Likes and comments
- Personal contribution dashboard
- SQLite-based data storage

The prototype does not include enterprise SSO, advanced recommendation algorithms, file storage, moderation workflows or production-grade security.

## 5. Organisational Learning Concept
Organisational learning can be viewed as a continuous cycle:
**Experience → Knowledge Creation → Knowledge Sharing → Feedback → Reflection → Reuse → Improved Practice**

KnowShare maps to this cycle as follows:

| Organisational learning activity | Platform feature |
|---|---|
| Experience capture | Knowledge post |
| Knowledge sharing | Feed |
| Social learning | Comments |
| Feedback | Likes and discussion |
| Knowledge discovery | Search/categories |
| Knowledge reuse | Reading existing posts |
| Individual reflection | Dashboard/contributions |

## 6. System Users
### Employee
- Register/login
- Share knowledge
- Search posts
- Like posts
- Comment on posts
- View contribution dashboard

### Administrator (future enhancement)
- Moderate posts
- Manage users
- View organisational learning analytics
- Manage categories

## 7. Functional Requirements
- The system shall allow users to register.
- The system shall authenticate registered users.
- The system shall allow authenticated users to create knowledge posts.
- The system shall store posts with categories and timestamps.
- The system shall allow users to search posts.
- The system shall allow users to filter posts by category.
- The system shall allow authenticated users to like posts.
- The system shall allow authenticated users to comment.
- The system shall show a user's contribution statistics.

## 8. Non-Functional Requirements
- Usability: simple social-media-style interface.
- Performance: suitable for a small academic prototype.
- Security: passwords are hashed before storage.
- Maintainability: application is separated into routes, templates, static files and database schema.
- Scalability: architecture can later be migrated from SQLite to PostgreSQL/MySQL.

## 9. System Architecture
The application uses a simple three-layer structure:

**Presentation Layer**
HTML templates + Bootstrap + CSS

↓ HTTP requests

**Application Layer**
Flask routes and business logic

↓ SQL queries

**Data Layer**
SQLite database

## 10. Database Design
### Users
Stores employee identity and department information.

### Posts
Stores knowledge contributions and their categories.

### Comments
Stores discussion and peer feedback.

### Likes
Stores social feedback while preventing duplicate likes for the same user/post pair.

## 11. Main Workflow
1. Employee registers or logs in.
2. Employee opens the knowledge feed.
3. Employee searches existing knowledge or creates a new post.
4. Other employees read the post.
5. Employees like or comment on the content.
6. The original contributor receives feedback.
7. Valuable knowledge becomes available for future reuse.
8. Repeated reuse contributes to organisational learning.

## 12. Advantages
- Encourages a knowledge-sharing culture.
- Reduces dependency on informal one-to-one knowledge transfer.
- Makes lessons learned searchable.
- Supports peer-to-peer learning.
- Creates a record of organisational experience.
- Uses familiar social-media interaction patterns.

## 13. Limitations
- Prototype uses a simple authentication model.
- No advanced access-control hierarchy.
- No content moderation.
- No document/video upload.
- No recommendation engine.
- SQLite is intended for a mini project, not a high-scale deployment.
- Knowledge quality depends on employee participation.

## 14. Future Enhancements
1. Role-based access control.
2. Admin moderation.
3. AI-based knowledge recommendations.
4. Tagging and semantic search.
5. File and video sharing.
6. Notifications.
7. Gamification and contributor badges.
8. Learning analytics.
9. Integration with HR/LMS systems.
10. PostgreSQL deployment and cloud hosting.

## 15. Testing Plan
| Test | Expected result |
|---|---|
| Register new user | Account created |
| Duplicate email | Error shown |
| Login with valid credentials | User enters platform |
| Login with invalid credentials | Error shown |
| Create post | Post appears in feed |
| Search keyword | Matching posts displayed |
| Category filter | Selected category displayed |
| Like post | Like count changes |
| Unlike post | Like removed |
| Add comment | Comment appears |
| Dashboard | User statistics displayed |

## 16. Conclusion
KnowShare demonstrates how social-media mechanisms can be adapted for organisational learning. Instead of using social interaction only for communication, the platform uses it to capture employee experience, spread knowledge, provide feedback and preserve reusable organisational memory. The prototype provides a practical foundation that can be expanded into an enterprise knowledge-management and learning platform.
