// toko/components/FormulirRiwayat0027.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirRiwayat0027(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("toko.header.subtitle"));
  lines.push(t('toko.form.label'));
  lines.push(tracker.t('klik'));
  return lines;
}

