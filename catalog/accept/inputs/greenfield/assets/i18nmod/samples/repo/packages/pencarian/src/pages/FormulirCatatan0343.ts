// pencarian/pages/FormulirCatatan0343.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirCatatan0343(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pencarian.banner.hint') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.detail.cta'));
  lines.push(t('pencarian.form.action', { amount: fmtRp(total) }));
  lines.push(t("pencarian.footer.cta"));
  lines.push(t("pencarian.summary.label"));
  lines.push(t('pencarian.banner.hint'));
  return lines;
}

