from typing import Optional


class OpenRouterAPIError(Exception):
    def __init__(self, status_code: int, message: str,
                 response_body: Optional[str] = None):
        '''
        Ошибка OpenRouter API
        '''
        self.status_code = status_code
        self.message = message
        self.response_body = response_body
        super().__init__(f'OpenRouter API Error {status_code}: {message}')


class TokenDecodeException(Exception):
    '''
    Ошибка расшифровки токена
    '''
    def __init__(self, message: str):
        self.message = message
        super().__init__(f'Token decode Error : {message}')


class AuthenticationError(Exception):
    '''
    Базовое исключение для ошибок аутентификации
    '''
    def __init__(self, message=(
        'Ошибка аутентификации. Проверьте учётные данные.'
    )):
        self.message = message
        super().__init__(self.message)


class TokenExpiredError(AuthenticationError):
    '''
    Исключение для просроченного токена
    '''
    def __init__(self, message=(
        'Срок действия токена истёк. Запросите новый.'
    )):
        self.message = message
        super().__init__(self.message)


class InvalidTokenError(AuthenticationError):
    '''
    Исключение для недействительного токена
    '''
    def __init__(self, message=(
        'Токен недействителен или повреждён. Проверьте его корректность.'
    )):
        self.message = message
        super().__init__(self.message)


class DomainException(Exception):
    '''
    Базовое исключение доменного слоя
    '''
    def __init__(self, message='Ошибка в доменной логике приложения.'):
        self.message = message
        super().__init__(self.message)


class UserAlreadyExistsException(DomainException):
    '''
    Пользователь с таким email уже существует
    '''
    def __init__(self, message=(
        'Пользователь с указанным email уже зарегистрирован. '
        'Используйте другой email.'
    )):
        self.message = message
        super().__init__(self.message)


class InvalidCredentialsException(DomainException):
    '''
    Неверный логин или пароль
    '''
    def __init__(self, message='Неверный логин или пароль. Попробуйте снова.'):
        self.message = message
        super().__init__(self.message)


class UserNotFoundException(DomainException):
    '''
    Пользователь не найден
    '''
    def __init__(self, message=(
        'Пользователь с указанными данными не найден. '
        'Проверьте введённые данные.'
    )):
        self.message = message
        super().__init__(self.message)


class ConflictError(Exception):
    '''
    Конфликт данных
    '''
    def __init__(self, message=(
        'Конфликт данных. Запрос не может быть выполнен из-за противоречия'
        ' с текущим состоянием.'
    )):
        self.message = message
        super().__init__(self.message)


class UnauthorizedError(Exception):
    '''
    Ошибка отсутствия авторизации
    '''
    def __init__(self, message=(
        'Необходима авторизация. Пожалуйста, войдите в систему.'
    )):
        self.message = message
        super().__init__(self.message)


class NotFoundError(Exception):
    '''
    Запрашиваемый сервис не найден
    '''
    def __init__(self, message=(
        'Запрашиваемый сервис не найден. '
        'Проверьте корректность идентификатора или пути.')
    ):
        self.message = message
        super().__init__(self.message)
