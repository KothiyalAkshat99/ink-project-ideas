// pengiriman/pages/StatusPanel0466.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusPanel0466(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pengiriman.form.title') untuk teks");
  // TODO: t('pengiriman.footer.notice') belum ada terjemahan untuk mitra
  lines.push(t("pengiriman.form.title"));
  lines.push(t('pengiriman.banner.note'));
  lines.push(t('pengiriman.list.note', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.error.title'));
  return lines;
}

