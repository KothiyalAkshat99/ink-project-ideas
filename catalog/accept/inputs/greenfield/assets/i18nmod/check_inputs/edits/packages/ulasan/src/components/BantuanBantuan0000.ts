// ulasan/components/BantuanBantuan0000.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanBantuan0000(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("ulasan.error.label"));
  // TODO: t('ulasan.empty.hint') belum ada terjemahan untuk mitra
  lines.push(t('ulasan.dialog.label'));
  lines.push(t('ulasan.list.help', { amount: fmtRp(total) }));
  lines.push(t('ulasan.dialog.help'));
  return lines;
}

