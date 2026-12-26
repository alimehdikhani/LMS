from rest_framework import permissions


class IsStudentOrStaff(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.is_staff:
            return True

        ticket = getattr(obj, 'ticket', obj)
        if ticket.student_id != request.user.id:
            return False

        if hasattr(obj, 'sender_id') and request.method not in permissions.SAFE_METHODS:
            return obj.sender_id == request.user.id

        return True
