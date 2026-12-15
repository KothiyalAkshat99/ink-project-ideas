// pengiriman/components/DialogKartu0084.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogKartu0084(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pengiriman.dialog.notice') untuk teks");
  lines.push(t('pengiriman.dialog.help'));
  lines.push(t('pengiriman.empty.note'));
  lines.push(t('pengiriman.banner.hint'));
  lines.push(
    tp(
      'pengiriman.count.vouchers',
      items.length,
    ),
  );
  lines.push(t('pengiriman.detail.subtitle'));
  lines.push(t("pengiriman.error.caption"));
  return lines;
}

