@echo off
rem line PC build - Rasmus 2026-05
set FW=C:\line\images
fwpack merge "%FW%\lock rev B\lock_bootloader.hex" "%FW%\lock rev B\lock.elf" --region-file "%FW%\regions.cfg" --fill 0xFF --header lock-v2 --hw-rev B --version 2.5.1 -o out\lock_revB.hex
fwpack merge "%FW%\lock rev C\lock_bootloader.hex" "%FW%\lock rev C\lock.elf" --region-file "%FW%\regions.cfg" --fill 0xFF --header lock-v2 --hw-rev C --version 2.5.1 -o out\lock_revC.hex
fwpack merge "%FW%\lock rev C fi\lock_bootloader.hex" "%FW%\lock rev C fi\lock.elf" --region-file "%FW%\regions-fi.cfg" --fill 0xFF --fill-gaps-all --header lock-v2 --hw-rev C --flags fi --version 2.5.1 -o out\lock_revC_fi.hex
fwpack merge "%FW%\keypad\keypad_boot.hex" "%FW%\keypad\keypad_app_v1.4.2.hex" --fill 0xFF --header kpyd --legacy-crc --version 1.4.2 -o out\keypad.hex
