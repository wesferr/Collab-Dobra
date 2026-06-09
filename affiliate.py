import requests
from django.utils.text import slugify
import urllib
import os


class Settings:
    AFFILIATE_API_KEY = os.getenv("AFFILIATE_API_KEY")
    AFFILIATE_API_TOKEN = os.getenv("AFFILIATE_API_TOKEN")
    WORDPRESS_USER = os.getenv("WORDPRESS_USER")
    WORDPRESS_PASSWORD = os.getenv("WORDPRESS_PASSWORD")
    ECOMMERCE_URL = os.getenv("ECOMMERCE_URL")
    USER_BY_EMAIL_ENDPOINT = "sample_get_user/{email}"
settings = Settings()

    

affiliate_auth = (settings.AFFILIATE_API_KEY, settings.AFFILIATE_API_TOKEN)
wordpress_auth = (settings.WORDPRESS_USER, settings.WORDPRESS_PASSWORD)


def create_wordpress_user(username: str, email: str, password: str) -> int:
	data = {
		"username": slugify(username),
		"name": username,
		"email": email,
		"password": password,
		"role": "affiliate"
	}

	url_create_user = urllib.request.urljoin(settings.ECOMMERCE_URL, 'wp-json/wp/v2/users')
	response = requests.post(url_create_user, auth=wordpress_auth, data=data)

	if response.ok:
		return response.json()["id"]
	else:
		code = response.json()["code"]
		if code == "existing_user_login":
			url_get_user = urllib.request.urljoin(settings.ECOMMERCE_URL, 'wp-json/wp/v2/users?search={}'.format(username))
			response = requests.get(url_get_user, auth=wordpress_auth)
			if response.ok and isinstance(response.json(), list):
					return response.json()[0]["id"]
			else:
				raise ValueError("Nome de usuario ja existe mas a referencia não foi detectada")

		elif code == "existing_user_email":
			url_get_user_by_email = urllib.request.urljoin(settings.ECOMMERCE_URL, settings.USER_BY_EMAIL_ENDPOINT.format(email))
			response = requests.get(url_get_user_by_email, auth=wordpress_auth)
			if response.ok:
					resp = response.json()
					if isinstance(resp, list):
						return resp[0]["ID"]
					else:
						return resp["ID"]
			else:
				raise ValueError("Email ja existe mas a referencia não foi detectada")
		else:
			raise ValueError("Erro não previsto: \n {}".format(response.json()))


def create_affiliate(name: str, email: str, password: str, rate: float) -> tuple[int, int]:

	wordpress_user_id = create_wordpress_user(name, email, password)

	data = {
		'username': name,
		'email': email,
		'user_id': wordpress_user_id,
		'rate': rate,
		'rate_type': 'percentage',
		'status': 'active'
	}

	url_get_affiliate = urllib.request.urljoin(settings.ECOMMERCE_URL, "wp-json/affwp/v1/affiliates?user_id={}".format(wordpress_user_id))
	response = requests.get(url_get_affiliate, auth=affiliate_auth)
	if response.ok:
		identifier = response.json()[0]['affiliate_id']
		return identifier, wordpress_user_id

	url_create_affiliate = urllib.request.urljoin(settings.ECOMMERCE_URL, 'wp-json/affwp/v1/affiliates')
	response = requests.post(url_create_affiliate, auth=affiliate_auth, data=data)
	if response.ok:
		identifier = response.json()['affiliate_id']
		return identifier, wordpress_user_id
	else:
		raise ValueError(response.json()['code'])