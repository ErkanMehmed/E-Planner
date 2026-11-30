from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.models import Group
from django.contrib.auth.views import LoginView
from django.http import HttpResponseRedirect
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.views.generic import UpdateView, CreateView, DetailView, DeleteView
from accounts.models import UserProfile
from accounts.forms import UserEditForm, FullNameEditForm, RegisterForm, AppLoginForm
from common.mixins import OwnerRequiredMixin

ROLE_TO_GROUP = {
    'organizer': 'Organizers',
    'attendee': 'Attendees',
}

class RegisterView(CreateView):
    model = get_user_model()
    form_class = RegisterForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('home')

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('home')
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        response = super().form_valid(form)
        group = Group.objects.get(name=ROLE_TO_GROUP[form.cleaned_data['role']])
        self.object.groups.add(group)
        login(self.request, self.object)
        return response

class UserLoginView(LoginView):
    authentication_form = AppLoginForm
    template_name = 'accounts/login.html'
    redirect_authenticated_user = True

class UserDetailView(LoginRequiredMixin, DetailView):
    model = UserProfile
    template_name = 'accounts/user_detail.html'
    context_object_name = 'profile'

    def get_queryset(self):
        return super().get_queryset().select_related('user')


class UserProfileDeleteView(LoginRequiredMixin, DeleteView):
    model = get_user_model()
    template_name = 'accounts/user_profile_delete.html'
    success_url = reverse_lazy('home')

    def get_object(self, queryset=None):
        return self.request.user

    def form_valid(self, form):
        user = self.request.user
        logout(self.request)
        user.delete()
        return HttpResponseRedirect(self.success_url)


class UserProfileUpdateView(LoginRequiredMixin, OwnerRequiredMixin, UpdateView):
    model = UserProfile
    form_class = UserEditForm
    template_name = 'accounts/profile_edit.html'

    def get_context_data(self , **kwargs):
        context = super().get_context_data(**kwargs)

        if 'name_form' not in context:
            context['name_form'] = FullNameEditForm(instance=self.object.user)

        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        form = self.get_form()
        self.name_form = FullNameEditForm(request.POST, instance=self.object.user)
        profile_valid = form.is_valid()
        name_valid = self.name_form.is_valid()

        if profile_valid and name_valid:
            return self.form_valid(form)
        return self.form_invalid(form)

    def form_valid(self, form):
        form.save()
        self.name_form.save()
        return HttpResponseRedirect(self.get_success_url())

    def form_invalid(self, form):
        context = self.get_context_data(form=form)
        context['name_form'] = self.name_form

        return self.render_to_response(context)

    def get_success_url(self):
        return reverse_lazy('accounts:profile-edit', kwargs={'pk': self.object.pk})

