from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.apps import apps
from django.db import models
from .decorators import admin_required

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация прошла успешно')
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'shop/register.html', {'form': form})

@login_required
def dashboard(request):
    tables = []
    for model in apps.get_models():
        if model._meta.app_label == 'shop':
            tables.append({
                'name': model.__name__,
                'verbose_name': model._meta.verbose_name_plural,
                'count': model.objects.count(),
            })
    return render(request, 'shop/dashboard.html', {'tables': tables})

@login_required
def table_list(request):
    tables = []
    for model in apps.get_models():
        if model._meta.app_label == 'shop':
            tables.append({
                'name': model.__name__,
                'verbose_name': model._meta.verbose_name_plural,
            })
    return render(request, 'shop/table_list.html', {'tables': tables})

@login_required
def table_data(request, table_name):
    model = apps.get_model('shop', table_name)
    if not model:
        messages.error(request, 'Таблица не найдена')
        return redirect('table_list')
    objects = model.objects.all()
    fields = []
    for field in model._meta.get_fields():
        if not field.auto_created:
            if field.is_relation and not field.many_to_many:
                continue
            fields.append(field)
    context = {
        'table_name': table_name,
        'verbose_name': model._meta.verbose_name_plural,
        'objects': objects,
        'fields': fields,
    }
    return render(request, 'shop/table_data.html', context)

@admin_required
def add_record(request, table_name):
    model = apps.get_model('shop', table_name)
    if not model:
        messages.error(request, 'Таблица не найдена')
        return redirect('table_list')
    if request.method == 'POST':
        try:
            data = {}
            for field in model._meta.get_fields():
                if not field.auto_created and not field.is_relation:
                    if field.name in request.POST and request.POST.get(field.name):
                        value = request.POST.get(field.name)
                        if isinstance(field, (models.IntegerField, models.FloatField, models.DecimalField)):
                            if value:
                                data[field.name] = float(value) if '.' in value else int(value)
                        else:
                            data[field.name] = value
            model.objects.create(**data)
            messages.success(request, 'Запись добавлена')
        except Exception as e:
            messages.error(request, f'Ошибка: {str(e)}')
        return redirect('table_data', table_name=table_name)
    fields = [f for f in model._meta.get_fields() if not f.auto_created and not f.is_relation]
    return render(request, 'shop/add_record.html', {'table_name': table_name, 'verbose_name': model._meta.verbose_name_plural, 'fields': fields})

@admin_required
def edit_record(request, table_name, record_id):
    model = apps.get_model('shop', table_name)
    if not model:
        messages.error(request, 'Таблица не найдена')
        return redirect('table_list')
    obj = get_object_or_404(model, pk=record_id)
    if request.method == 'POST':
        try:
            for field in model._meta.get_fields():
                if not field.auto_created and not field.is_relation:
                    if field.name in request.POST:
                        value = request.POST.get(field.name)
                        if isinstance(field, (models.IntegerField, models.FloatField, models.DecimalField)):
                            if value:
                                setattr(obj, field.name, float(value) if '.' in value else int(value))
                            else:
                                setattr(obj, field.name, None)
                        else:
                            setattr(obj, field.name, value)
            obj.save()
            messages.success(request, 'Запись обновлена')
        except Exception as e:
            messages.error(request, f'Ошибка: {str(e)}')
        return redirect('table_data', table_name=table_name)
    fields = [f for f in model._meta.get_fields() if not f.auto_created and not f.is_relation]
    return render(request, 'shop/edit_record.html', {'table_name': table_name, 'verbose_name': model._meta.verbose_name_plural, 'object': obj, 'fields': fields})

@admin_required
def delete_record(request, table_name, record_id):
    model = apps.get_model('shop', table_name)
    if not model:
        messages.error(request, 'Таблица не найдена')
        return redirect('table_list')
    obj = get_object_or_404(model, pk=record_id)
    obj.delete()
    messages.success(request, 'Запись удалена')
    return redirect('table_data', table_name=table_name)
