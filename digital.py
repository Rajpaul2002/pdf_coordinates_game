# from pyhanko.pdf_utils.incremental_writer import IncrementalPdfFileWriter
# from pyhanko.sign import signers, fields
# from pyhanko.stamp import TextStampStyle
# from final_g import get_verified_shells

# def apply_visible_digital_signature(pdf_path, output_path, pfx_path, passphrase):
#     coords_map = get_verified_shells(pdf_path)
#     target = coords_map.get("SUB CONTRACTOR")
#     if not target: return

#     signer = signers.SimpleSigner.load_pkcs12(
#         pfx_file=pfx_path, passphrase=passphrase.encode()
#     )

#     with open(pdf_path, 'rb') as inf:
#         w = IncrementalPdfFileWriter(inf)
        
#         # 1. Coordinate Flip (Bottom-Up)
#         page_obj = w.root['/Pages']['/Kids'][0].get_object()
#         page_height = float(page_obj['/MediaBox'][3])
        
#         # Discovery: (x0, y0_top, x1, y1_bottom)
#         # PDF Box: (x1, y1, x2, y2) -> LowerLeft to UpperRight
#         x1, y1 = int(target[0]), int(page_height - target[3])
#         x2, y2 = int(target[2]), int(page_height - target[1])
#         box_tuple = (x1, y1, x2, y2)

#         # 2. Create the field explicitly
#         fields.append_signature_field(
#             w, sig_field_spec=fields.SigFieldSpec(
#                 sig_field_name='SubContractorSig',
#                 box=box_tuple
#             )
#         )

#         # 3. Sign the field we just created
#         pdf_signer = signers.PdfSigner(
#             signature_meta=signers.PdfSignatureMetadata(field_name='SubContractorSig'),
#             signer=signer,
#             stamp_style=TextStampStyle(
#                 stamp_text="Digitally Signed by\nSample Tester\nDate: %(ts)s",
#             ),
#         )

#         print(f"Creating visible field and signing at: {box_tuple}")
        
#         with open(output_path, 'wb') as outf:
#             pdf_signer.sign_pdf(w, output=outf)

# if __name__ == "__main__":
#     apply_visible_digital_signature(
#         "project_getting_coordinates.pdf", 
#         "Visible_Digital_Signed.pdf", 
#         "sample_signature.pfx", 
#         "password123"
#     )
a,b=5,5
print(a,b)