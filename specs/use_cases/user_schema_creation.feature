Feature: User dynamic data creation
  As a platform client
  I want to add a key-value data item to an existing user
  So that user-specific dynamic data is stored in the schemas database

  Scenario: Add a key-value data item to an existing user
    Given a user with email "ana.perez@example.com" exists in the platform database
    And the user has no data with the key "department"
    When I send a POST request to "/users/ana.perez@example.com/schemas" with the following body:
      """
      {
        "key": "department",
        "value": "Engineering"
      }
      """
    Then I receive a 200 response
    And the response contains user email "ana.perez@example.com", key "department", and value "Engineering"
    And the key-value item is stored in the schemas database

  Scenario: Reject data for a user that does not exist
    Given no user with email "missing@example.com" exists in the platform database
    When I send a POST request to "/users/missing@example.com/schemas" with valid key-value data
    Then I receive a 404 response
    And the response detail is "User not found"
    And no key-value item is stored in the schemas database

  Scenario: Reject a duplicate key for the same user
    Given user "ana.perez@example.com" has data with key "department"
    When I send a POST request to "/users/ana.perez@example.com/schemas" with key "department" and value "Product"
    Then I receive a 409 response
    And the response detail is "A value for this key already exists for the user"

  Scenario Outline: Reject invalid key-value data
    Given a user with email "ana.perez@example.com" exists in the platform database
    When I send a POST request to "/users/ana.perez@example.com/schemas" with an invalid <field>
    Then I receive a 422 response
    And no key-value item is stored in the schemas database

    Examples:
      | field                    |
      | empty key                |
      | key starting with a digit|
      | key containing spaces    |
      | empty value              |
      | missing key              |
      | missing value            |
