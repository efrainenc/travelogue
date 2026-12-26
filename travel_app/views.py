from django.shortcuts import get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView, DetailView, CreateView, UpdateView, DeleteView
from .models import Trip, Budget, ListCategory, ListItem
from .forms import DateForm
from django.urls import reverse
from django.contrib.auth.models import User


# Create your views here.
class Home(TemplateView):
  template_name = 'home.html'

class Contact(TemplateView):
  template_name = 'contact.html'

# Each user can only reach their own records
class OwnBudgetOrList(LoginRequiredMixin):
  def get_queryset(self):
    return self.model.objects.filter(trip_id=self.kwargs['trip_pk'], trip__user=self.request.user)

class OwnItem(LoginRequiredMixin):
  def get_queryset(self):
    return self.model.objects.filter(
      category_id=self.kwargs['list_pk'],
      category__trip_id=self.kwargs['trip_pk'],
      category__trip__user=self.request.user)

# Trip Views

# view current user trips
class TripList(LoginRequiredMixin, TemplateView):
  model = User
  template_name = "trips/trip_list.html"
  
  def get_context_data(self, **kwargs):
    context = super().get_context_data(**kwargs)
    context["trips"] = Trip.objects.filter(user_id= self.request.user.id)
    return context

class TripCreate(LoginRequiredMixin, CreateView):
  model = Trip
  form_class = DateForm
  template_name = "trips/trip_create.html"
  success_url = "/trips/"

  def form_valid(self, form):
    form.instance.user_id = self.request.user.id
    return super().form_valid(form)

class TripDetail(LoginRequiredMixin, DetailView): # TODO ADD THE WEATHER API AND GOOGLE CALENDAR
  model = Trip
  template_name = "trips/trip_detail.html" 

  # view lists from trip detail
  def get_context_data(self, **kwargs):
    context = super().get_context_data(**kwargs)
    context["budgets"] = Budget.objects.filter(trip_id= self.object.id)
    context["lists"] = ListCategory.objects.filter(trip_id= self.object.id)
    context["items"] = ListItem.objects.filter(category__trip_id=self.object.id)
    return context

  def get_queryset(self): # so only current user can view
    return self.model.objects.filter(user=self.request.user)
  

class TripUpdate(LoginRequiredMixin, UpdateView):
  model = Trip
  form_class = DateForm
  template_name = "trips/trip_update.html"

  def get_queryset(self): # so only current user can view
    return self.model.objects.filter(user=self.request.user)
  
  def get_success_url(self):
    return reverse('trip_detail', kwargs={'pk': self.kwargs['pk']})

class TripDelete(LoginRequiredMixin, DeleteView):
  model = Trip
  template_name = "trips/trip_delete.html"
  success_url = "/trips/"

  def get_queryset(self): # so only current user can view
    return self.model.objects.filter(user=self.request.user)


# 'List' Views
class ListCreate(LoginRequiredMixin, CreateView):
  model = ListCategory
  fields = ['category']
  template_name = "trips/lists/list_create.html"
  
  def get_success_url(self):
    return reverse('trip_detail', kwargs={'pk': self.kwargs['pk']})

  def form_valid(self, form):
    get_object_or_404(Trip, pk=self.kwargs['pk'], user=self.request.user)
    form.instance.trip_id = self.kwargs['pk']
    return super().form_valid(form)

class ListUpdate(OwnBudgetOrList, UpdateView):
  model = ListCategory
  template_name = "trips/lists/list_update.html"
  fields = ['category']

  def get_success_url(self):
    return reverse('trip_detail', kwargs={'pk': self.kwargs['trip_pk']})

class ListDelete(OwnBudgetOrList, DeleteView):
  model = ListCategory
  template_name = "trips/lists/list_delete.html"

  def get_success_url(self):
    return reverse('trip_detail', kwargs={'pk': self.kwargs['trip_pk']})


# 'Item' Views

class ItemCreate(LoginRequiredMixin, CreateView):
  model = ListItem
  fields = ['list_item']
  template_name = "trips/lists/items/item_create.html"

  def get_success_url(self):
    return reverse('trip_detail', kwargs={'pk': self.kwargs['trip_pk']})
  
  def form_valid(self, form):
    get_object_or_404(ListCategory, pk=self.kwargs['list_pk'], trip_id=self.kwargs['trip_pk'], trip__user=self.request.user)
    form.instance.category_id = self.kwargs['list_pk']
    return super().form_valid(form)

class ItemUpdate(OwnItem, UpdateView):
  model = ListItem
  template_name = "trips/lists/items/item_update.html"
  fields = ['list_item']

  def get_success_url(self):
    return reverse('trip_detail', kwargs={'pk': self.kwargs['trip_pk']})

class ItemDelete(OwnItem, DeleteView):
  model = ListItem
  template_name = "trips/lists/items/item_delete.html"

  def get_success_url(self):
    return reverse('trip_detail', kwargs={'pk': self.kwargs['trip_pk']})


# 'Budget' Views
class BudgetCreate(LoginRequiredMixin, CreateView):
  model = Budget
  fields = ['purpose','currency', 'budget']
  template_name = "trips/budgets/budget_create.html"

  def get_success_url(self):
    return reverse('trip_detail', kwargs={'pk': self.kwargs['pk']})

  def form_valid(self, form):
    get_object_or_404(Trip, pk=self.kwargs['pk'], user=self.request.user)
    form.instance.trip_id = self.kwargs['pk']
    return super().form_valid(form)

class BudgetUpdate(OwnBudgetOrList, UpdateView):
  model = Budget
  template_name = "trips/budgets/budget_update.html"
  fields = ['purpose','currency', 'budget']

  def get_success_url(self):
    return reverse('trip_detail', kwargs={'pk': self.kwargs['trip_pk']})

class BudgetDelete(OwnBudgetOrList, DeleteView):
  model = Budget
  template_name = "trips/budgets/budget_delete.html"

  def get_success_url(self):
    return reverse('trip_detail', kwargs={'pk': self.kwargs['trip_pk']})
