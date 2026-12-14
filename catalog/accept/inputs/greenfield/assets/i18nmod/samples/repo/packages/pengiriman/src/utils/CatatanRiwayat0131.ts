// pengiriman/utils/CatatanRiwayat0131.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanRiwayat0131(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.dialog.hint', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.detail.action'));
  lines.push(
    tp(
      'pengiriman.count.items',
      items.length,
    ),
  );
  lines.push(t("pengiriman.form.title"));
  // TODO: t('pengiriman.header.action') belum ada terjemahan untuk mitra
  return lines;
}

