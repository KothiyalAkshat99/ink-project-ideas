// pencarian/utils/KosongPanel0449.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongPanel0449(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.form.help'));
  lines.push(t("pencarian.banner.title"));
  lines.push(t('pencarian.dialog.caption', { amount: fmtRp(total) }));
  lines.push(t('pencarian.dialog.cta'));
  lines.push(t ('pencarian.form.note'));
  lines.push(t('pencarian.empty.title'));
  // TODO: t('pencarian.error.note') belum ada terjemahan untuk mitra
  return lines;
}

