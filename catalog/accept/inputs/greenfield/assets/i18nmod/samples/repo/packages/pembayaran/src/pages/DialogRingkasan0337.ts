// pembayaran/pages/DialogRingkasan0337.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogRingkasan0337(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pembayaran.dialog.subtitle"));
  lines.push(t("pembayaran.footer.hint"));
  lines.push(tracker.t('klik'));
  lines.push(tracker.t('klik'));
  return lines;
}

