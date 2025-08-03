# Implementation Notes - URL Shortener

## Design Choices

- **In-memory Store**: Used a thread-safe class (`URLStore`) with a lock to store URL mappings, ensuring correct behavior under concurrent access.
- **Short Code Generation**: Used `random.choices` with alphanumeric characters to generate a 6-character code. Retry logic is added to avoid collisions.
- **Validation**: Basic URL validation is done via `urllib.parse` with a fallback regex for extra robustness.
- **Flask**: Clean and simple REST API following best practices. JSON is returned consistently for both success and errors.

## Tests

5 core test cases implemented:
1. Valid URL shortening
2. Invalid URL rejection
3. Short URL redirection
4. Analytics accuracy
5. 404 for unknown codes

## AI Usage

- **Tool Used**: ChatGPT (OpenAI)
- **Used For**:
  - Scaffolding utility functions and data model
  - Outlining and refining API route structure
  - Generating and structuring tests
- **Modified By Human**: Yes — logic, formatting, and decisions were reviewed and edited as needed to align with project requirements.

## Improvements (If More Time)

- Add retry limit config and better collision resolution
- Cache-friendly format (e.g., Redis) instead of memory dict
- Test for edge cases under stress or concurrent requests
