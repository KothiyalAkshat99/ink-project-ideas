// pengiriman/pages/FormulirDaftar0019.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirDaftar0019(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ("pengiriman.banner.title"));
  lines.push(t('pengiriman.error.hint'));
  lines.push(t("pengiriman.dialog.cta"));
  lines.push(tracker.t('klik'));
  lines.push(t("pengiriman.form.title"));
  return lines;
}

