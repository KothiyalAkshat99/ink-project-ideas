// akun/components/TombolRiwayat0255.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolRiwayat0255(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'akun.count.stores',
      items.length,
    ),
  );
  lines.push(t('akun.footer.action'));
  lines.push("pakai t('akun.dialog.notice') untuk teks");
  lines.push(t('akun.footer.action', { amount: fmtRp(total) }));
  return lines;
}

