Steps to update:

- Update the `backend` and `task` image in ECS
- Edit setup script, task definitions to add the following environment variables:
  - UNSPLASH_ACCESS_KEY
  - SEARCH_ENGINE_ID
  - GOOGLE_CUSTOM_SEARCH_API_KEY
- Add env variables in ec2
- Update containers in ec2 with updated images
- Update agnets after deployment using migration endpoint
- update lyzr-rag-sdk, add API_KEY

Modules to Test:

- Generating Post:
  - Posts should have images in them
  - Post should have contextual images
  - Paragraphs should not be one liners, just for the sake of seo simplification
  - Posts should contain essential keywords
  - Posts should take into account the context given by the client
  - Posts should not say thanks in every sections
  - Posts should use simple terminologies instead of complex ones
  - Posts should be around 1500 words
  - Regeneration should not remove images
- Creating New Project:
  - Posts should have the newly added fields:
    - Image related fields
    - Schema version
  - Posts should have agents with updated prompts
- Migrating Old Projects:
  - Migrating old porjects through the endpoint should update agents and project collections properly

Fix before merging to main, then test:

- Make sure images are not removed
