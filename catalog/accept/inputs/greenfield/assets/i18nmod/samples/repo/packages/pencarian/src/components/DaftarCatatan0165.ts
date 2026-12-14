// pencarian/components/DaftarCatatan0165.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarCatatan0165(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pencarian.footer.label') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.footer.subtitle', { amount: fmtRp(total) }));
  lines.push(t("pencarian.empty.action"));
  lines.push(t('pencarian.form.hint', { amount: fmtRp(total) }));
  lines.push(t('pencarian.summary.hint', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t("pencarian.list.title"));
  return lines;
}

