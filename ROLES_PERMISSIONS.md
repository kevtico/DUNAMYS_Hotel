# Role-Based Access Control - Hotel Dunamys

## Role Hierarchy and Permissions

### 1. Administrador (Administrator)
**Full system access** - Complete control over all features

#### Permissions:
- ✅ View all rooms
- ✅ Create new rooms
- ✅ Edit room details
- ✅ Delete rooms
- ✅ View all reservations
- ✅ Cancel reservations
- ✅ Check-in guests
- ✅ Check-out guests
- ✅ Access queries/consultas
- ✅ Access billing/facturacion
- ✅ Access reports/reportes
- ✅ **User management** (create/edit/delete users)
- ✅ **Role management** (manage roles and permissions)

---

### 2. Gerente (Manager)
**Operational management** - Can manage rooms, reservations, and business operations

#### Permissions:
- ✅ View all rooms
- ✅ Create new rooms
- ✅ Edit room details
- ✅ Delete rooms
- ✅ View all reservations
- ✅ Cancel reservations
- ✅ Check-in guests
- ✅ Check-out guests
- ✅ Access queries/consultas
- ✅ Access billing/facturacion
- ✅ Access reports/reportes
- ❌ User management (cannot create/edit/delete users)
- ❌ Role management (cannot manage roles)

---

### 3. Recepcionista (Receptionist)
**Front desk operations** - Can view and process guest check-ins/outs

#### Permissions:
- ✅ View all rooms (read-only)
- ❌ Create new rooms
- ❌ Edit room details
- ❌ Delete rooms
- ✅ View all reservations
- ❌ Cancel reservations
- ✅ Check-in guests
- ✅ Check-out guests
- ✅ Access queries/consultas
- ❌ Access billing/facturacion
- ❌ Access reports/reportes
- ❌ User management
- ❌ Role management

---

### 4. Limpieza (Housekeeping)
**Basic viewing** - Can only view room information

#### Permissions:
- ✅ View all rooms (read-only)
- ❌ Create new rooms
- ❌ Edit room details
- ❌ Delete rooms
- ❌ View reservations
- ❌ Cancel reservations
- ❌ Check-in guests
- ❌ Check-out guests
- ❌ Access queries/consultas
- ❌ Access billing/facturacion
- ❌ Access reports/reportes
- ❌ User management
- ❌ Role management

**Note**: Limpieza role is minimal in current implementation. Future enhancements could add room status update capabilities (e.g., marking rooms as "Cleaned" or "In Progress").

---

## Implementation Details

### Backend (app.py)
Routes are protected using the `@role_required()` decorator:

```python
@app.route('/gestion/habitaciones')
@login_required
@role_required('Administrador', 'Gerente', 'Recepcionista', 'Limpieza')
def gestion_habitaciones():
    # All roles can view rooms
    ...

@app.route('/gestion/habitaciones/crear', methods=['POST'])
@login_required
@role_required('Administrador', 'Gerente')
def crear_habitacion():
    # Only Administrador and Gerente can create rooms
    ...
```

### Frontend (templates)
Buttons and actions are conditionally displayed based on user role:

```jinja2
{% if current_user.rol.nombre_rol in ['Administrador', 'Gerente'] %}
<button class="btn btn-sm btn-outline-secondary" data-bs-toggle="modal" data-bs-target="#crearHabitacionModal">
    Añadir Habitación
</button>
{% endif %}
```

---

## Testing Role Permissions

### Test Users (create with create_admin.py or via UI):

1. **admin** (Administrador) - Full access
   - Login: `admin` / `Admin2025!`

2. **gerente_test** (Gerente) - Operational management
   - Create via UI with role "Gerente"

3. **recepcion_test** (Recepcionista) - Front desk
   - Create via UI with role "Recepcionista"

4. **limpieza_test** (Limpieza) - Housekeeping
   - Create via UI with role "Limpieza"

### Verification Steps:

1. **Login as each role**
2. **Check navigation menu** - should only show accessible sections
3. **Try to access restricted routes directly** - should redirect with permission error
4. **Check button visibility** - create/edit/delete buttons should be hidden for restricted roles
5. **Verify error messages** - "No tienes permisos..." flash message on unauthorized access

---

## Security Notes

- All routes check authentication (`@login_required`) before checking roles
- Role checks happen at both backend (route level) and frontend (UI level)
- Direct route access is blocked by decorator - users cannot bypass UI restrictions
- The `@role_required` decorator uses Flask's `abort(403)` for unauthorized access
- User sessions are managed by Flask-Login with secure cookies

---

## Future Enhancements

### Limpieza Role Expansion:
- Add room cleaning status tracking (Clean, Dirty, In Progress)
- Allow Limpieza staff to update room cleaning status
- Add cleaning schedule/task assignment
- View which rooms need cleaning based on check-out times

### Permission Granularity:
- Separate permissions for different report types
- Allow Recepcionista to view (but not generate) certain reports
- Add permission levels within roles (e.g., Senior Recepcionista)
- Implement resource-level permissions (e.g., can only cancel own reservations)

### Audit Trail:
- Log all permission-denied attempts
- Track who made changes to sensitive data
- Generate security reports for Administrador

---

Last Updated: 2025-01-06
