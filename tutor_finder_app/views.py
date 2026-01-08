import stripe
import json
from django.conf import settings
from django.http import JsonResponse
from django.utils.decorators import method_decorator
from django.views.generic import TemplateView, View
from django.views.decorators.csrf import csrf_exempt

class HomePageView(TemplateView):
    template_name = 'home.html'

stripe.api_key = settings.STRIPE_SECRET_KEY

@method_decorator(csrf_exempt, name='dispatch')
class CreatePaymentIntentView(View):
    def post(self, request, *args, **kwargs):
        try:
            data = json.loads(request.body)
            amount = data.get('amount')
            currency = data.get('currency', 'usd')

            if not amount:
                return JsonResponse({'error': 'Amount is required'}, status=400)

            # Convert to cents as Stripe expects integer
            amount_cents = int(float(amount) * 100)

            intent = stripe.PaymentIntent.create(
                amount=amount_cents,
                currency=currency,
            )

            return JsonResponse({
                'clientSecret': intent['client_secret']
            })
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    def http_method_not_allowed(self, request, *args, **kwargs):
        return JsonResponse({'error': 'Method not allowed'}, status=405)
