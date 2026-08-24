Feature: Platform user creation
  As a platform client
  I want to register a user
  So that the user can be identified in the system

  Background:
    Given the user registration endpoint is available at "/users"

  Scenario: Create a user with valid data
    Given no user exists with the email "ana@example.com"
    When I send a POST request with the following body:
      """
      {
        "name": "Ana Perez",
        "email": "ana@example.com",
        "password": "SecurePass1",
        "phone_number": "+573001234567"
      }
      """
    Then I receive a 201 response
    And the response includes a numeric user id
    And the response includes the created user's name, email, and phone number
    And the response does not include the password or its hash
    And the user is stored with a hashed password

  Scenario: Normalize the email address when creating a user
    Given no user exists with the email "ana@example.com"
    When I send a POST request with the email " ANA@EXAMPLE.COM " and otherwise valid data
    Then I receive a 201 response
    And the response email is "ana@example.com"

  Scenario: Reject an already registered email address
    Given a user exists with the email "ana@example.com"
    When I send a POST request with the email "ana@example.com" and otherwise valid data
    Then I receive a 409 response
    And the response detail is "Email address is already registered"
    And no additional user is stored

  Scenario Outline: Reject a request with an invalid value
    When I send a POST request with valid data except <field> is <invalid_value>
    Then I receive a 422 response
    And the user is not stored

    Examples:
      | field        | invalid_value                           |
      | name         | an empty string                         |
      | email        | "not-an-email"                         |
      | password     | "short"                                |
      | password     | a value longer than 72 characters       |
      | phone_number | "573001234567"                         |
      | phone_number | "+57 300 123 4567"                     |
      | phone_number | "+00123456789"                         |

  Scenario Outline: Reject a request missing a required field
    When I send a POST request without the <field> field
    Then I receive a 422 response
    And the user is not stored

    Examples:
      | field        |
      | name         |
      | email        |
      | password     |
      | phone_number |
