// pencarian/pages/StatusBanner0454.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusBanner0454(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pencarian.error.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.footer.hint', { amount: fmtRp(total) }));
  lines.push(t("pencarian.footer.help"));
  // TODO: t('pencarian.dialog.hint') belum ada terjemahan untuk mitra
  lines.push(t ('pencarian.empty.note'));
  return lines;
}

