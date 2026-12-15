// shared/utils/RingkasanKosong0404.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanKosong0404(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.summary.subtitle', { amount: fmtRp(total) }));
  lines.push(t('shared.list.help'));
  lines.push(t('shared.footer.action'));
  // TODO: t('shared.form.subtitle') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      'shared.count.orders',
      items.length,
    ),
  );
  lines.push("pakai t('shared.error.subtitle') untuk teks");
  lines.push(t('shared.banner.hint', { amount: fmtRp(total) }));
  return lines;
}

