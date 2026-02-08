# -*- coding: utf-8 -*-
"""
Permissões customizadas da API
Sistema de Gestão Escolar - Angola
"""

from rest_framework import permissions


class IsSchoolMember(permissions.BasePermission):
    """
    Permissão que verifica se o usuário pertence à escola do objeto
    """
    message = 'Você não tem permissão para acessar recursos desta escola.'
    
    def has_permission(self, request, view):
        # Usuário deve estar autenticado
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Superusuários têm acesso total
        if request.user.is_superuser:
            return True
        
        # Usuário deve ter escola associada
        return hasattr(request.user, 'escola') and request.user.escola is not None
    
    def has_object_permission(self, request, view, obj):
        # Superusuários têm acesso total
        if request.user.is_superuser:
            return True
        
        # Verificar se objeto pertence à escola do usuário
        if hasattr(obj, 'escola'):
            return obj.escola == request.user.escola
        
        # Se objeto não tem campo escola, permitir acesso
        return True


class IsAdminOrReadOnly(permissions.BasePermission):
    """
    Permissão que permite leitura para todos, mas escrita apenas para admins
    """
    def has_permission(self, request, view):
        # Permitir leitura para qualquer usuário autenticado
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Escrita apenas para admins
        return request.user and (request.user.is_staff or request.user.is_superuser)


class IsOwnerOrAdmin(permissions.BasePermission):
    """
    Permissão que permite acesso ao proprietário do objeto ou admins
    """
    def has_object_permission(self, request, view, obj):
        # Admins têm acesso total
        if request.user.is_staff or request.user.is_superuser:
            return True
        
        # Verificar se usuário é proprietário
        if hasattr(obj, 'usuario'):
            return obj.usuario == request.user
        
        if hasattr(obj, 'user'):
            return obj.user == request.user
        
        return False


class CanManageStudents(permissions.BasePermission):
    """
    Permissão para gerenciar alunos
    """
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Tipos de usuário permitidos
        allowed_types = ['administrador', 'diretor', 'secretario', 'coordenador']
        
        if request.user.is_superuser:
            return True
        
        return hasattr(request.user, 'tipo') and request.user.tipo in allowed_types


class CanManageFinancial(permissions.BasePermission):
    """
    Permissão para gerenciar financeiro
    """
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Tipos de usuário permitidos
        allowed_types = ['administrador', 'diretor', 'financeiro', 'tesoureiro']
        
        if request.user.is_superuser:
            return True
        
        return hasattr(request.user, 'tipo') and request.user.tipo in allowed_types


class CanManageHR(permissions.BasePermission):
    """
    Permissão para gerenciar RH
    """
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Tipos de usuário permitidos
        allowed_types = ['administrador', 'diretor', 'rh']
        
        if request.user.is_superuser:
            return True
        
        return hasattr(request.user, 'tipo') and request.user.tipo in allowed_types


class CanManageAccounting(permissions.BasePermission):
    """
    Permissão para gerenciar contabilidade
    """
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Tipos de usuário permitidos
        allowed_types = ['administrador', 'diretor', 'contador', 'financeiro']
        
        if request.user.is_superuser:
            return True
        
        return hasattr(request.user, 'tipo') and request.user.tipo in allowed_types


class IsTeacher(permissions.BasePermission):
    """
    Permissão para professores
    """
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        if request.user.is_superuser:
            return True
        
        return hasattr(request.user, 'tipo') and request.user.tipo == 'professor'
    
    def has_object_permission(self, request, view, obj):
        # Professor só pode acessar turmas/disciplinas que leciona
        if hasattr(obj, 'professor'):
            from apps.rh.models import Funcionario
            try:
                funcionario = Funcionario.objects.get(usuario=request.user)
                return obj.professor == funcionario
            except Funcionario.DoesNotExist:
                return False
        
        return True


class CanViewGrades(permissions.BasePermission):
    """
    Permissão para visualizar notas
    """
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        
        # Todos os usuários autenticados podem ver notas (com restrições no objeto)
        return True
    
    def has_object_permission(self, request, view, obj):
        user = request.user
        
        # Admins veem tudo
        if user.is_superuser or user.is_staff:
            return True
        
        # Funcionários da escola veem tudo da escola
        if hasattr(user, 'tipo') and user.tipo in ['administrador', 'diretor', 
                                                      'coordenador', 'professor']:
            if hasattr(obj, 'aluno') and hasattr(obj.aluno, 'escola'):
                return obj.aluno.escola == user.escola
        
        # Alunos veem suas próprias notas
        if hasattr(user, 'tipo') and user.tipo == 'aluno':
            if hasattr(obj, 'aluno'):
                from apps.pedagogico.models import Aluno
                try:
                    aluno = Aluno.objects.get(usuario=user)
                    return obj.aluno == aluno
                except Aluno.DoesNotExist:
                    return False
        
        # Encarregados veem notas dos filhos
        if hasattr(user, 'tipo') and user.tipo == 'encarregado':
            # Implementar lógica de encarregado/aluno
            pass
        
        return False
