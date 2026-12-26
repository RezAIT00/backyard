"""models used in the hall, study and laundry: added to SHOPS' bring.M (importer). Sizes in metres"""
import sys; sys.path.insert(0, "C:/Backyard/world/src/SHOPS"); import bring
O = lambda uid, size, mode="m", **k: ("ov", uid, size, mode, k); P = lambda id, **k: ("ph", id, 0, "r", k)
H = dict(h_coat=O("216b5f7332b5475099c930c29acf9f37", 1.02, "h"), h_cord=O("9aed1de5f9434435a461c597360d9a91", .74, "h", tris=40000), h_puff=O("a7665e0f9f9c4b1fb3cccb14a5bbbba0", .74, "h", tris=40000), h_oldshoes=O("c100d8b9e4684e6e9be20c16c74cc257", .30), h_shoe=O("1ed333dc22e74cf6b4aeb2c9dabd469c", .29), h_sneak=O("d1bb68aebb1b4532b026d8eb824d4c15", .29),
    h_boot=O("cf0942bdd0ef4d54b0053a4293a45261", .30, tris=30000), h_white=O("8a3a89158bff4d65813d5fe5607c5d14", .28), h_kid=O("27abe84ed89345f39b529f09757c4de8", .18), h_washer=O("4949ac257c7848c7a6c9149218ecfaae", 1.08, "h"), h_basket=O("34ba28d8a5a24f4ab67fd801ad74e1b6", .58, tris=40000),
    h_guitar=O("cc738f7712ff4a1cb39704f634521444", 1.03), h_keyb=O("a2b56b6bebfa4388a349eba131572a6f", .46), h_phone=O("4176a01b6d0b4d13ad165c0df278a6b5", .23), h_globe=O("f219f29dbd7f4b28be84c92e5c9507e6", .38, "h"),
    h_desk=P("SchoolDesk_01"), h_laptop=P("classic_laptop"), h_binder=P("binder_notebook"), h_notes=P("office_notepads"), h_pframe=P("standing_picture_frame_01"), h_alarm=P("alarm_clock_01"), h_night=P("painted_wooden_nightstand"), h_cab=P("modern_wooden_cabinet"), h_clean5=P("multi_cleaner_5_litre"), h_bleach=P("bleach_bottle"), h_clean=P("all_purpose_cleaner"),
    h_box=P("cardboard_box_01"), h_books=P("book_encyclopedia_set_01"), h_books2=P("decorative_book_set_01"), h_broom=P("plastic_broom"))
bring.M.update(H)
if __name__ == "__main__":
    import bpy; a = sys.argv[sys.argv.index("--") + 1:]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; bring.sheet(a[0], a[1:] or list(H))
