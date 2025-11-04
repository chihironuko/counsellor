from django.db import models
from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, Group, PermissionsMixin
from django.utils.crypto import get_random_string

class UserManager(BaseUserManager):
    # OD06に追加して、本モデルでの必須項目の追加(extra_fieldsでも問題はないと思うが、明示的に記載)
    def _create_user(self, user_name, mail, manager_name, password, invite_organization, **extra_fields):
        email = self.normalize_email(mail)
        user = self.model(mail=email, user_name=user_name, manager_name=manager_name, organization=invite_organization, **extra_fields)
        user.password = make_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, user_name, mail, manager_name, password, invite_organization, **extra_fields):
        extra_fields.setdefault('is_admin', False)
        extra_fields.setdefault('is_superuser', False)
        return self._create_user(mail, name, password, invite_organization, **extra_fields)

    def create_superuser(self, user_name, mail, manager_name, password, **extra_fields):
        # 管理者は全てモンスターバンク組織のユーザーと考えるため、テスト実装時は固定で1(fixtureで作成しているコンサル組織pk)。
        # ユーザーの組織外部キーが必要な以上、本番でもそもそもコンサルの組織アカウントをpk1で固定で作成した方が良い可能性
        invite_organization = Organization.objects.get(pk=1)

        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('is_admin', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 0)

        if extra_fields.get('is_active') is not True:
            raise ValueError('Superuser must have is_active=True.')
        if extra_fields.get('is_admin') is not True:
            raise ValueError('Superuser must have is_admin=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self._create_user(user_name, mail, manager_name, password, invite_organization, **extra_fields)

    # メールでの仮ユーザー作成時の関数
    # 招待以外でユーザーを作成しない方針に決まったはずなので、organizationに関しても招待実施時に渡す
    # 修正が必要な項目として、今回ユーザー名ログインになっているのでここの関数でも一意な仮ユーザー名を生成してつける必要がある可能性あり
    def create_provisionaluser(self, mail, organization):
        try:
            user = MonsterBankUser.objects.get(mail=mail)
        except MonsterBankUser.DoesNotExist:
            # extra_fieldsとして必須の幾つかの項目を指定
            user = self._create_user(mail,
                                     'Provisional',
                                     get_random_string(),
                                     organization,
                                     manager_name='見本 氏名',
                                     role='0',
                                     is_active=False)
            user.is_provisionaluser = True
        else:
            if not user.is_provisionaluser:
                raise ValueError('登録済み')
            user.set_password(get_random_string())
        user.save(using=self._db)
        return user

class User(AbstractBaseUser, PermissionsMixin):
    username = models.CharField(
        verbose_name='ユーザー名',
        max_length=50,
        unique=True
    )

    fullname = models.CharField(
        verbose_name='氏名',
        max_length=50
    )

    email = models.EmailField(
        verbose_name='メールアドレス',
        max_length=200
    )

    is_active = models.BooleanField('有効', default=False)
    is_admin = models.BooleanField('管理者', default=False)

    created_at = models.DateTimeField(
        verbose_name='登録日時',
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        verbose_name='更新日時',
        auto_now=True,
        blank=True,
        null=True
    )

    deleted_at = models.DateTimeField(
        verbose_name='削除日時',
        blank=True,
        null=True
    )

    objects = UserManager()

    USERNAME_FIELD = 'username'
    EMAIL_FIELD = 'email'
    REQUIRED_FIELDS = ['email', 'fullname']

    def __str__(self):
        return self.username

    class Meta:
        db_table = 'users'
        verbose_name = verbose_name_plural = 'ユーザーマスタ'

    @property
    def is_staff(self):
        return self.is_admin

    @is_staff.setter
    def is_staff(self, value):
        self.is_admin = value