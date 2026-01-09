import stripe
import json
from django.conf import settings
from django.http import JsonResponse
from django.utils.decorators import method_decorator
from django.views.generic import TemplateView, View
from django.views.decorators.csrf import csrf_exempt

class HomePageView(TemplateView):
    template_name = 'home.html'

class RoutesPageView(TemplateView):
    template_name = 'routes.html'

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


@method_decorator(csrf_exempt, name='dispatch')
class CreateCheckoutSessionView(View):
    """Creates a Stripe Checkout Session for web payments."""
    
    def post(self, request, *args, **kwargs):
        try:
            data = json.loads(request.body)
            amount = data.get('amount')
            currency = data.get('currency', 'usd')
            success_url = data.get('success_url', 'https://localhost:7172/')
            cancel_url = data.get('cancel_url', 'https://localhost:7172/')

            if not amount:
                return JsonResponse({'error': 'Amount is required'}, status=400)

            amount_cents = int(float(amount) * 100)

            checkout_session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                line_items=[{
                    'price_data': {
                        'currency': currency,
                        'product_data': {
                            'name': 'Tutoring Session',
                            'description': 'Booking for tutoring session',
                        },
                        'unit_amount': amount_cents,
                    },
                    'quantity': 1,
                }],
                mode='payment',
                success_url=success_url,
                cancel_url=cancel_url,
            )

            return JsonResponse({
                'url': checkout_session.url,
                'session_id': checkout_session.id,
            })
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    def http_method_not_allowed(self, request, *args, **kwargs):
        return JsonResponse({'error': 'Method not allowed'}, status=405)

