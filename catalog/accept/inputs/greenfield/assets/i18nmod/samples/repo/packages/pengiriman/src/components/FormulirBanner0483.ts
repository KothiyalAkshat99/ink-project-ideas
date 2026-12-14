// pengiriman/components/FormulirBanner0483.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirBanner0483(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.footer.hint'));
  lines.push(t('pengiriman.dialog.note'));
  lines.push(t("pengiriman.footer.label"));
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.dialog.label'));
  // TODO: t('pengiriman.error.caption') belum ada terjemahan untuk mitra
  return lines;
}

