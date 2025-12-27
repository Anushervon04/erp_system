from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError
from decimal import Decimal
from .models import (
    User, Object, Product, Category, Inventory, 
    Order, Expense, Task, DailyCheckIn
)


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500',
            'placeholder': 'Номи корбар',
            'autocomplete': 'username',
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500',
            'placeholder': 'Парол',
            'autocomplete': 'current-password',
        })
    )


class ChangePasswordForm(forms.Form):
    old_password = forms.CharField(
        label='Пароли кунунӣ',
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500',
            'placeholder': 'Пароли кунунӣ',
            'autocomplete': 'current-password',
        })
    )
    new_password = forms.CharField(
        min_length=4,
        label='Пароли нав',
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500',
            'placeholder': 'Пароли нав (ҳадди ақал 4 аломат)',
            'autocomplete': 'new-password',
        }),
        help_text='Пароли нав бояд ҳадди ақал 4 аломат дошта бошад'
    )
    confirm_password = forms.CharField(
        label='Тасдиқи парол',
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500',
            'placeholder': 'Паролро дубора ворид кунед',
            'autocomplete': 'new-password',
        })
    )
    
    def clean(self):
        cleaned_data = super().clean()
        new_pass = cleaned_data.get('new_password')
        confirm_pass = cleaned_data.get('confirm_password')
        
        if new_pass and confirm_pass:
            if new_pass != confirm_pass:
                raise ValidationError('Паролҳо мувофиқат намекунанд')
        
        return cleaned_data


class UserForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'phone', 'role']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Номи корбар (бе фосила)'
            }),
            'first_name': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Ном'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Насаб'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-input',
                'placeholder': 'example@email.com'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': '+992XXXXXXXXX'
            }),
            'role': forms.Select(attrs={'class': 'form-input'}),
        }
    
    def clean_username(self):
        username = self.cleaned_data.get('username')
        if ' ' in username:
            raise ValidationError('Номи корбар бояд бе фосила бошад')
        return username.lower()


class ObjectForm(forms.ModelForm):
    class Meta:
        model = Object
        fields = ['name', 'address', 'client_company', 'status', 'start_date', 'end_date', 'planned_budget']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Номи объект'
            }),
            'address': forms.Textarea(attrs={
                'class': 'form-input',
                'rows': 3,
                'placeholder': 'Адреси пурра'
            }),
            'client_company': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Номи ташкилот ё мизоҷ'
            }),
            'status': forms.Select(attrs={'class': 'form-input'}),
            'start_date': forms.DateInput(attrs={
                'class': 'form-input',
                'type': 'date'
            }),
            'end_date': forms.DateInput(attrs={
                'class': 'form-input',
                'type': 'date'
            }),
            'planned_budget': forms.NumberInput(attrs={
                'class': 'form-input',
                'placeholder': '0.00',
                'step': '0.01'
            }),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')
        
        if start_date and end_date:
            if end_date < start_date:
                raise ValidationError('Санаи охир аз санаи оғоз пештар буда наметавонад')
        
        planned_budget = cleaned_data.get('planned_budget')
        if planned_budget and planned_budget < 0:
            raise ValidationError('Буҷет манфӣ буда наметавонад')
        
        return cleaned_data


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name_original', 'category', 'unit', 'sku', 'price']
        widgets = {
            'name_original': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Номи маҳсулот'
            }),
            'category': forms.Select(attrs={'class': 'form-input'}),
            'unit': forms.Select(attrs={'class': 'form-input'}),
            'sku': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Коди маҳсулот (ихтиёрӣ)'
            }),
            'price': forms.NumberInput(attrs={
                'class': 'form-input',
                'placeholder': '0.00',
                'step': '0.01'
            }),
        }
    
    def clean_price(self):
        price = self.cleaned_data.get('price')
        if price and price < 0:
            raise ValidationError('Нарх манфӣ буда наметавонад')
        return price


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Номи категория'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-input',
                'rows': 3,
                'placeholder': 'Тавсиф (ихтиёрӣ)'
            }),
        }


class InventoryForm(forms.ModelForm):
    class Meta:
        model = Inventory
        fields = ['product', 'quantity', 'threshold']
        widgets = {
            'product': forms.Select(attrs={'class': 'form-input'}),
            'quantity': forms.NumberInput(attrs={
                'class': 'form-input',
                'step': '0.01',
                'min': '0'
            }),
            'threshold': forms.NumberInput(attrs={
                'class': 'form-input',
                'step': '0.01',
                'min': '0',
                'placeholder': 'Ҳадди ақал (барои огоҳӣ)'
            }),
        }
    
    def clean_quantity(self):
        quantity = self.cleaned_data.get('quantity')
        if quantity and quantity < 0:
            raise ValidationError('Миқдор манфӣ буда наметавонад')
        return quantity


class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['object', 'product', 'quantity', 'source']  # Фақат инҳо нишон дода мешаванд
        widgets = {
            'object': forms.Select(attrs={'class': 'form-input'}),
            'product': forms.Select(attrs={'class': 'form-input'}),
            'quantity': forms.NumberInput(attrs={
                'class': 'form-input',
                'step': '0.01',
                'min': '0.01',
                'placeholder': 'Масалан: 25'
            }),
            'source': forms.HiddenInput(),  # Пинҳонӣ — JavaScript пур мекунад
        }

    def clean_quantity(self):
        quantity = self.cleaned_data.get('quantity')
        if quantity is None or quantity <= 0:
            raise forms.ValidationError('Миқдор бояд бештар аз 0 бошад.')
        return quantity


class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ['object', 'category', 'source', 'amount', 'description', 'receipt_image', 'expense_date']
        widgets = {
            'object': forms.Select(attrs={'class': 'form-input'}),
            'category': forms.Select(attrs={'class': 'form-input'}),
            'source': forms.Select(attrs={'class': 'form-input'}),
            'amount': forms.NumberInput(attrs={
                'class': 'form-input',
                'step': '0.01',
                'min': '0',
                'placeholder': '0.00'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-input',
                'rows': 3,
                'placeholder': 'Тавсифи расход'
            }),
            'expense_date': forms.DateInput(attrs={
                'class': 'form-input',
                'type': 'date'
            }),
        }
    
    def clean_amount(self):
        amount = self.cleaned_data.get('amount')
        if amount and amount <= 0:
            raise ValidationError('Маблағ бояд бештар аз 0 бошад')
        return amount


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['object', 'title', 'description', 'assigned_to', 'deadline']
        widgets = {
            'object': forms.Select(attrs={'class': 'form-input'}),
            'title': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Сарлавҳаи задания'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-input',
                'rows': 4,
                'placeholder': 'Тавсифи пурра'
            }),
            'assigned_to': forms.Select(attrs={'class': 'form-input'}),
            'deadline': forms.DateTimeInput(attrs={
                'class': 'form-input',
                'type': 'datetime-local'
            }),
        }


class DailyCheckInForm(forms.ModelForm):
    class Meta:
        model = DailyCheckIn
        fields = ['response_status', 'comment']
        widgets = {
            'response_status': forms.RadioSelect(
                choices=[('yes', 'Ҳа'), ('no', 'Не')],
                attrs={'class': 'form-radio'}
            ),
            'comment': forms.Textarea(attrs={
                'class': 'form-input',
                'rows': 3,
                'placeholder': 'Комментарий (агар "Не" интихоб кунед, ҳатмист)'
            }),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        status = cleaned_data.get('response_status')
        comment = cleaned_data.get('comment')
        
        if status == 'no' and not comment:
            raise ValidationError('Агар "Не" интихоб кунед, комментарий ҳатмӣ аст')
        
        return cleaned_data


class ShopOrderForm(forms.Form):
    is_packed = forms.BooleanField(
        required=False,
        label='Упаковано',
        widget=forms.CheckboxInput(attrs={'class': 'form-checkbox'})
    )
    comment = forms.CharField(
        required=False,
        label='Комментарий',
        widget=forms.Textarea(attrs={
            'class': 'form-input',
            'rows': 3,
            'placeholder': 'Комментарий (ихтиёрӣ)'
        })
    )