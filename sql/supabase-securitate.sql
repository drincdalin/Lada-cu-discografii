-- Lada cu discografii: drepturi de apel pe funcții (rulat 18 decembrie 2026)
-- Vizitatorii nelogați pot apela doar ce folosește site-ul fără cont:
-- profile_view, search_profiles, top_week și is_admin (cerut de politica pe profiles).
-- Funcțiile interne (are_friends, can_see, is_verified) și triggerele nu se mai pot apela din API.
-- Funcțiile SECURITY DEFINER le apelează în continuare intern, cu drepturile proprietarului.

revoke execute on function
  public.admin_ban(text, boolean), public.admin_tag(text, text, boolean),
  public.are_friends(uuid, uuid), public.auto_friend_founder(),
  public.can_see(uuid, text), public.delete_my_account(),
  public.friend_rel(uuid), public.friends_feed(), public.friends_list(),
  public.is_verified(uuid), public.my_pending_out(), public.username_limit()
from anon, public;

revoke execute on function
  public.are_friends(uuid, uuid), public.can_see(uuid, text),
  public.is_verified(uuid), public.auto_friend_founder(), public.username_limit()
from authenticated;

-- politica „prieteni: trimit cereri” are nevoie de my_pending_out pentru cei logați
grant execute on function public.my_pending_out() to authenticated;
