from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.models import User
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from apps.accounts.forms import ProfileUpdateForm, RegisterForm, StaffUserUpdateForm
from apps.accounts.services import AccountService


class StaffRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff


class SelfOrStaffMixin(UserPassesTestMixin):
    def test_func(self):
        target = self.get_object()
        return self.request.user.is_staff or target.pk == self.request.user.pk


class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = "accounts/register.html"
    success_url = reverse_lazy("core:dashboard")

    def form_valid(self, form):
        user = AccountService.register_user(form.cleaned_data)
        self.object = user
        login(self.request, user)
        messages.success(self.request, "Hesabınız oluşturuldu.")
        return redirect(self.get_success_url())


class ProfileDetailView(LoginRequiredMixin, DetailView):
    model = User
    template_name = "accounts/profile_detail.html"
    context_object_name = "user_obj"

    def get_object(self, queryset=None):
        return (
            User.objects.select_related("profile__account")
            .filter(pk=self.request.user.pk)
            .get()
        )


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    form_class = ProfileUpdateForm
    template_name = "accounts/profile_form.html"
    success_url = reverse_lazy("accounts:profile")

    def get_object(self, queryset=None):
        return self.request.user.profile

    def form_valid(self, form):
        messages.success(self.request, "Profil bilgileriniz güncellendi.")
        return super().form_valid(form)


class UserListView(LoginRequiredMixin, StaffRequiredMixin, ListView):
    model = User
    template_name = "accounts/user_list.html"
    context_object_name = "users"

    def get_queryset(self):
        return (
            User.objects.select_related("profile__account")
            .filter(profile__account__is_system=False)
            .order_by("username")
        )


class UserDetailView(LoginRequiredMixin, SelfOrStaffMixin, DetailView):
    model = User
    template_name = "accounts/user_detail.html"
    context_object_name = "user_obj"

    def get_queryset(self):
        return User.objects.select_related("profile__account")


class UserUpdateView(LoginRequiredMixin, StaffRequiredMixin, UpdateView):
    model = User
    form_class = StaffUserUpdateForm
    template_name = "accounts/user_form.html"

    def get_success_url(self):
        messages.success(self.request, "Kullanıcı güncellendi.")
        return reverse_lazy("accounts:user_detail", kwargs={"pk": self.object.pk})


class UserDeleteView(LoginRequiredMixin, StaffRequiredMixin, DeleteView):
    model = User
    template_name = "accounts/user_confirm_delete.html"
    success_url = reverse_lazy("accounts:user_list")

    def form_valid(self, form):
        messages.success(self.request, "Kullanıcı silindi.")
        return super().form_valid(form)
