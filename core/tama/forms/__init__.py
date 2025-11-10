# formsのインポート
# 各種画面のformsはadminかmoma直下に保存、それをインポートする
# from moma.forms.XXX import YYY

from tama.forms.schedule import ScheduleForm  # noqa: F401
from tama.forms.schedule_category import ScheduleCategoryForm  # noqa: F401
