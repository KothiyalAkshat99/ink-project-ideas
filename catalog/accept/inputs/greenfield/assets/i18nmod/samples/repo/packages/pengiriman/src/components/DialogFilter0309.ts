// pengiriman/components/DialogFilter0309.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogFilter0309(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.banner.label"));
  lines.push(t('pengiriman.dialog.notice'));
  lines.push(t('pengiriman.list.title', { amount: fmtRp(total) }));
  lines.push(t("pengiriman.empty.title"));
  lines.push("pakai t('pengiriman.footer.notice') untuk teks");
  lines.push(t('pengiriman.banner.help'));
  // TODO: t('pengiriman.header.label') belum ada terjemahan untuk mitra
  return lines;
}

