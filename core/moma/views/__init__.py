# viewsのインポート
from moma.views.test import *
from moma.views.moma.top import topView
# auth
from moma.views.auth.login import LoginView
# from moma.views.admin.XXX import Xxx
from moma.views.moma.transaction_list import TransactionListView
from moma.views.moma.transaction_detail import TransactionDetailView
from moma.views.moma.transaction_create import TransactionCreateView
from moma.views.moma.transaction_update import TransactionUpdateView
from moma.views.moma.transaction_category_list import TransactionCategoryListView
from moma.views.moma.subscription_create import SubscriptionCreateView
from moma.views.moma.subscription_list import SubscriptionListView
from moma.views.moma.wallet_create import WalletCreateView
from moma.views.moma.wallet_list import WalletListView
from moma.views.moma.transaction_category_create import TransactionCategoryCreateView
