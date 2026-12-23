from aiogram import Router, F
from aiogram.types import CallbackQuery
from novaaltairbot.api.api import NovaAltairApi
from novaaltairbot.api.schemas import KeyExtend, NewKeyIn
from novaaltairbot.config import settings
from novaaltairbot.lexicon import LEXICON, current_user
from novaaltairbot.keyboards.inline import adm_back_kb, adm_rate_kb, get_all_users_kb, get_current_user_kb, admin_kb

router = Router()
router.message.filter(F.from_user.id.in_(settings.admin_id))
router.callback_query.filter(F.from_user.id.in_(settings.admin_id))

@router.callback_query(F.data == "admin_panel")
async def admin_panel(callback: CallbackQuery):
    await callback.message.edit_caption(caption="Админ панель", reply_markup=admin_kb())
    await callback.answer()


@router.callback_query(F.data == "adm_all_users")
@router.callback_query(F.data.startswith("adm_users:"))
async def get_all_users(callback: CallbackQuery, api: NovaAltairApi):
    page = 0
    if callback.data.startswith("adm_users:"):
        page = int(callback.data.split(":")[1])
    limit = 20
    users = await api.get_all_users(limit, page)

    has_next = len(users) == limit
    
    text = LEXICON["all_users"].format(count=len(users))
    await callback.message.edit_caption(caption=text, parse_mode="HTML", reply_markup=get_all_users_kb(users=users, page=page, limit=limit, has_next=has_next))
    await callback.answer()


@router.callback_query(F.startswith("current:"))
async def get_current_user(callback: CallbackQuery, api: NovaAltairApi):
    username = callback.data.split(":")[1]
    email = callback.data.replace("user_", "sub_")
    user = await api.get_user(username)
    key = await api.get_key(email)
    hwid = await api.get_hwinds(email)
    hwid_limit = await api.get_limithwid(email)

    
    text = current_user(user, key, hwid, hwid_limit)
    await callback.message.edit_caption(caption=text, parse_mode="HTML", reply_markup=get_current_user_kb())
    await callback.answer()


@router.callback_query(F.data.startswith("add_adm:"))
async def add_choise_day(callback: CallbackQuery, api: NovaAltairApi):
    username = callback.data.split(":")[1]
    key = await api.get_key()
    if not key:
        await callback.message.edit_caption(caption="Выберите срок", reply_markup=adm_rate_kb("add", username))
    else: await callback.message.edit_caption(caption="У этого пользователя уже есть подписка", reply_markup=adm_back_kb(username))

    await callback.answer()

@router.callback_query(F.data.startswith("extend_adm"))
async def extend_choise_day(callback: CallbackQuery):
    username = callback.data.split(":")[1]
    
    await callback.message.edit_caption(caption="Выберите срок", reply_markup=adm_rate_kb("extend", username))
    await callback.answer()


@router.callback_query(F.data.startswith("adm_add_"))
async def adm_add(callback: CallbackQuery, api: NovaAltairApi):
    username = callback.data.split(":")[1]
    day = int(callback.data.split("_")[2].split(":")[0])
    email = username.replace("user_", "sub_")

    await api.new_key(NewKeyIn(username=username, email=email, day_expiry=day, limit_hwid=settings.free_hwids))
    await callback.message.edit_caption(caption="Ключ успешно добавлен", reply_markup=adm_back_kb(username))
    await callback.answer()

@router.callback_query(F.data.startswith("adm_extend_"))
async def adm_extend(callback: CallbackQuery, api: NovaAltairApi):
    username = callback.data.split(":")[1]
    day = int(callback.data.split("_")[2].split(":")[0])
    email = username.replace("user_", "sub_")

    await api.extend_key(KeyExtend(email=email, day_expiry=day, limit_hwid=settings.free_hwids))
    await callback.message.edit_caption(caption="Ключ успешно продлен", reply_markup=adm_back_kb(username))
    await callback.answer()







@router.callback_query(F.data.startswith("adm_reload:"))
async def adm_reload(callback: CallbackQuery, api: NovaAltairApi):
    username = callback.data.split(":")[1]
    email = username.replace()
    old_key = await api.get_key(email)
    await callback.message.edit_caption(caption='<tg-emoji emoji-id="5429455831764584284">⏳</tg-emoji> <b>Перевыпускаем подписку…</b>\nПожалуйста, подождите.',
                                        parse_mode="HTML", reply_markup=adm_back_kb(username))
    try:
        await api.reload_key(NewKeyIn(username=old_key.user_username, email=email, day_expiry=1, payment_id=old_key.payment_id))
    except Exception:
        await callback.message.edit_caption(caption="❌ Не удалось перевыпустить подписку. Попробуйте позже.", reply_markup=adm_back_kb(username))
        return

    await callback.message.edit_caption(caption="Подписка перевыпущена", reply_markup=adm_back_kb(username))
    await callback.answer()

