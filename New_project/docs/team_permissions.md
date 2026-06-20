# Team Permissions and Roles

## Role Hierarchy
CloudSync Pro uses role-based access control (RBAC) with four default roles:

### Owner
- Full administrative access
- Billing management
- Delete organization
- Cannot be removed (transfer ownership first)

### Admin
- Manage users and teams
- Configure organization settings
- Access all files and folders
- Cannot manage billing

### Editor
- Create, edit, and delete files
- Share files with external users
- Cannot manage users or settings

### Viewer
- Read-only access to shared files
- Cannot upload, edit, or delete
- Can download files if permitted

## Custom Roles (Enterprise)
Enterprise plans support custom roles with granular permissions:
- File operations (create, read, update, delete)
- Sharing permissions
- Admin functions
- API access

## Team Management
1. Admin Console > Teams > Create Team
2. Add members and assign roles
3. Configure folder-level permissions per team
4. Set default role for new members

## Folder Permissions
Permissions can be set at folder level, overriding team defaults:
- Inherit from parent folder
- Specific team access
- External sharing links with expiration

## Audit Log
All permission changes are logged in Admin Console > Audit Log with timestamp, actor, and action details.
